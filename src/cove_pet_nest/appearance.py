"""Public adoption recipes shared with the browser's species catalog."""
import json
import unicodedata
from pathlib import Path

from .store import NestError

CATALOG = json.loads((Path(__file__).parent / 'web/appearance-catalog.json').read_text('utf-8'))
FIELD_LABELS = {'body_type':'体型', 'coat':'体色', 'skin':'肤色', 'fur':'毛羽或鳞片',
                'eyes':'双眼', 'eyes_left':'宠物自身左眼', 'eyes_right':'宠物自身右眼', 'accessory':'配饰'}


def option(options, value):
    for item in options:
        if item['value'] == value:
            return item
    raise NestError('invalid_appearance')


def recipe_fields(kind, recipe):
    bodies = CATALOG['species'].get(kind)
    if not bodies or not isinstance(recipe, dict) or not recipe:
        raise NestError('invalid_appearance')
    body = option(bodies, recipe.get('body_type', bodies[0]['value']))
    fields = {'body_type': bodies}
    for field, key in [('coat','coats'), ('skin','skins'), ('fur','fur')]:
        if body[key]:
            fields[field] = body[key]
    if 'eyes_left' in recipe or 'eyes_right' in recipe:
        if not {'eyes_left','eyes_right'} <= recipe.keys():
            raise NestError('invalid_appearance')
        fields.update(eyes_left=CATALOG['eyes'], eyes_right=CATALOG['eyes'])
    else:
        fields['eyes'] = CATALOG['eyes']
    fields['accessory'] = CATALOG['accessories']
    return fields


def normalize(kind, recipe):
    if recipe is None:
        return None
    fields = recipe_fields(kind, recipe)
    chosen = {k: option(opts, recipe.get(k, opts[0]['value']))['value'] for k, opts in fields.items()}
    for field, description in [('coat','color_description'), ('skin','color_description'), ('accessory','accessory_description')]:
        if chosen.get(field) == 'custom':
            text = recipe.get(description)
            if not isinstance(text, str):
                raise NestError('invalid_appearance')
            text = ' '.join(unicodedata.normalize('NFC', text).split())
            if not 1 <= len(text) <= 60 or any(unicodedata.category(c) in ('Cc','Cf') for c in text):
                raise NestError('invalid_appearance')
            chosen[description] = text
    if recipe.keys() - chosen.keys():
        raise NestError('invalid_appearance')
    return chosen


def describe(kind, recipe):
    fields = recipe_fields(kind, recipe)
    labels = []
    for key, options in fields.items():
        label = option(options, recipe[key])['label']
        if recipe[key] == 'custom':
            label = recipe['accessory_description' if key == 'accessory' else 'color_description']
        labels.append(f'{FIELD_LABELS[key]}（{label}）')
    return '、'.join(labels)
