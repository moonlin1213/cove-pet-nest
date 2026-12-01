// Populate body-dependent choices from the same catalog used by the image worker.
export function mountAppearance(kind, toggle, panel, summary) {
  const values = {};
  let catalog;
  const labels = {body_type:'体型',coat:'体色',skin:'肤色',fur:'毛羽或鳞片',
    eyes_left:'宠物自身左眼',eyes_right:'宠物自身右眼',accessory:'配饰',
    accessory_description:'配饰描述',color_description:'颜色描述'};
  function reset() {
    toggle.checked = false;
    toggle.closest('label').hidden = kind.value === 'egg';
    for (const key of Object.keys(values)) delete values[key];
    panel.replaceChildren();
    panel.hidden = summary.hidden = true;
  }
  function render() {
    panel.replaceChildren();
    panel.hidden = summary.hidden = !toggle.checked;
    if (!toggle.checked || !catalog) return;
    const bodies = catalog.species[kind.value];
    const fields = new Map();
    function field(key, options) {
      const label = document.createElement('label');
      label.textContent = labels[key];
      const el = document.createElement(options ? 'select' : 'input');
      if (options) {
        for (const o of options) el.add(new Option(o.label, o.value));
        if (options.some(o=>o.value===values[key])) el.value=values[key];
        el.onchange=()=>{
          values[key]=el.value;
          if (['body_type','coat','skin','accessory'].includes(key)) {
            render();
            panel.querySelector('[name="'+key+'"]')?.focus();
          } else preview();
        };
      } else {
        el.maxLength=60;
        el.required=true;
        el.value=values[key] || '';
        el.oninput=()=>{values[key]=el.value;preview();};
      }
      values[key]=el.value;
      el.setAttribute('aria-label', labels[key]);
      el.name=key;
      fields.set(key,el);
      label.append(el);
      panel.append(label);
    }
    function preview() {
      const text=Array.from(fields,([key,el])=>{
        const value=el.selectedOptions?.[0]?.textContent ?? el.value;
        return value && value!=='自定义…' ? labels[key]+' '+value : '';
      });
      summary.textContent=text.filter(Boolean).join(' · ')+'。接回家后由你的小屋图片服务生成专属模样。';
    }
    field('body_type', bodies);
    const body=bodies.find(o=>o.value===values.body_type);
    for (const [key,choices] of [['coat',body.coats],['skin',body.skins],['fur',body.fur]]) {
      if (choices.length) field(key,choices);
    }
    if (['coat','skin'].some(key=>fields.get(key)?.value==='custom')) field('color_description');
    field('eyes_left',catalog.eyes);
    field('eyes_right',catalog.eyes);
    field('accessory',catalog.accessories);
    if (values.accessory==='custom') field('accessory_description');
    preview();
  }
  toggle.onchange=async()=>{
    if (toggle.checked && !catalog) {
      try {
        const response=await fetch('/static/appearance-catalog.json');
        if (!response.ok) throw Error();
        catalog=await response.json();
      } catch {
        if (!toggle.checked) return;
        summary.hidden=false;
        summary.textContent='外观选项未能加载，请取消勾选后重新选择。';
        return;
      }
    }
    render();
  };
  kind.addEventListener('change',reset);
  reset();
  return {reset, read() {
    if (!toggle.checked) return {};
    if (!catalog || !panel.childElementCount) throw Error('外观选项正在加载。');
    const appearance={};
    for (const el of panel.querySelectorAll('select,input')) appearance[el.name]=el.value;
    return {appearance};
  }};
}
