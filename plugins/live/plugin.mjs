// MyST document transform. Leave the notebook nodes available for static rendering.
const widget = decodeURIComponent(new URL('./widget.mjs', import.meta.url).pathname)
  .replace(/^\/(?=[A-Za-z]:)/, '');
function relative(file, target) {
  const from = file.replaceAll('\\', '/').split('/').slice(0, -1);
  const to = target.split('/');
  while (from.length && from[0] === to[0]) { from.shift(); to.shift(); }
  return [...from.map(() => '..'), ...to].join('/');
}
function transform(tree, file) {
  let index = 0;
  function visit(parent) {
    if (!parent.children) return;
    parent.children = parent.children.flatMap(block => {
      if (block.kind !== 'notebook-code') { visit(block); return [block]; }
      const code = block.children.find(n => n.type === 'code' && n.executable);
      if (!code || !/^python3?$/i.test(code.lang) || !code.value.trim()) return [block];
      const tags = [...(block.data?.tags ?? []), ...(block.tags ?? []), ...(code.tags ?? [])];
      if (tags.some(t => ['disable-execution-cell','remove-input','hide-input','remove-cell'].includes(t))) return [block];
      const id = 'live-python-' + (++index);
      block.class = [block.class,id].filter(Boolean).join(' ');
      return [{type:'anywidget', esm:relative(file.path,widget), id,
        model:{code:code.value, id, index}}, block];
    });
  }
  visit(tree);
}
export default { name:'Live Python', transforms:[
  { name:'live-python', stage:'document', plugin:() => transform }
]};
