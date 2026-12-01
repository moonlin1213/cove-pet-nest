import asyncio
import pytest

from cove_pet_nest.store import NestError
from test_evolution import Portraits, grow, nest


def test_recipe_follows_pet_through_arrival_and_growth(tmp_path):
    provider = Portraits()
    room = nest(tmp_path, provider)
    recipe = dict(body_type='sphynx', skin='custom', color_description='雾蓝',
                  eyes_left='blue', eyes_right='amber', accessory='custom',
                  accessory_description='小帆船吊坠')
    result = room.adopt('cat', '测试猫', 'arrival', actor='user', appearance=recipe)
    assert result['status'] == 'preparing'
    assert room.adopt('cat', '测试猫', 'arrival', actor='user', appearance=recipe) == result
    with pytest.raises(NestError):
        room.adopt('cat', '测试猫', 'arrival', actor='user', appearance={**recipe,'eyes_left':'green'})
    assert asyncio.run(room.tick())['status'] == 'success'
    grow(room, result['pet']['id'], 40, 7)
    assert asyncio.run(room.tick())['status'] == 'success'
    assert len(provider.briefs) == 2
    for brief in provider.briefs:
        assert recipe.items() <= brief['appearance'].items()
    assert provider.references[1]


@pytest.mark.parametrize('kind,recipe', [('egg',{'eyes':'blue'}),('dog',{'body_type':'sphynx'}),
    ('cat',{'eyes_left':'blue'}),('cat',{'coat':'custom','color_description':' '}),('snake',{'prompt':'自由输入'})])
def test_invalid_recipe_never_creates_pet(tmp_path, kind, recipe):
    room = nest(tmp_path)
    with pytest.raises(NestError):
        room.adopt(kind,'测试','invalid',actor='user',appearance=recipe)
    assert room.store.state()['total'] == 0


def test_image_request_describes_exact_eyes_colors_and_accessory():
    import base64
    import httpx
    import json
    from cove_pet_nest.appearance import normalize
    from cove_pet_nest.images.transport import ImageTransport
    from test_hatch import atlas

    def receive(request):
        prompt = json.loads(request.content)['prompt']
        for text in ['宠物自身左眼（紫色）', '宠物自身右眼（湖蓝）', '雾灰', '小帆船']:
            assert text in prompt
        return httpx.Response(200, json={'data':[{'b64_json':base64.b64encode(atlas()).decode()}]})

    transport = ImageTransport('https://images.example.test/generate','demo','fake-key',
                               http_transport=httpx.MockTransport(receive))
    for kind in ['cat','dog','snake','lizard','snow_leopard','parrot']:
        recipe = normalize(kind, dict(coat='custom',color_description='雾灰',eyes_left='purple',
                                      eyes_right='blue',accessory='custom',accessory_description='小帆船'))
        asyncio.run(transport.generate({'kind':kind,'appearance':recipe}))
