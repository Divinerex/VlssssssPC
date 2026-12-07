const fs = require("fs");
const src = fs.readFileSync(__dirname + "/../pr2-js/js/data.js", "utf8");
const test = `
;(function(){
function check(build) {
  const chosen = {};
  for (const c of CATEGORY_ORDER) chosen[c] = build[c] ? COMPONENTS.find(x => x.id === build[c]) : null;
  const msgs = [];
  const missing = CATEGORY_ORDER.filter(c => !chosen[c]);
  if (missing.length) msgs.push("missing: " + missing.join(","));
  const {cpu, motherboard, ram, gpu, psu, case: k, cooler} = chosen;
  if (cpu && motherboard && cpu.meta.socket !== motherboard.meta.socket) msgs.push("socket: " + cpu.meta.socket + " vs " + motherboard.meta.socket);
  if (motherboard && ram && motherboard.meta.ram_type !== ram.meta.ram_type) msgs.push("ram: " + motherboard.meta.ram_type + " vs " + ram.meta.ram_type);
  if (cpu && gpu && psu) {
    const need = cpu.meta.tdp + gpu.meta.tdp + 150;
    if (psu.meta.watts < need) msgs.push("psu: " + psu.meta.watts + "W < " + need + "W");
  }
  if (caseCAndGpu(k, gpu)) msgs.push("gpu length: " + gpu.meta.length + " > " + k.meta.gpu_max_length);
  if (k && cooler && cooler.meta.height > k.meta.cooler_max_height) msgs.push("cooler height: " + cooler.meta.height + " > " + k.meta.cooler_max_height);
  return msgs;
}
function caseCAndGpu(k, gpu) { return k && gpu && gpu.meta.length > k.meta.gpu_max_length; }
const bad = check({cpu: 2, motherboard: 21, ram: 7, gpu: 9, ssd: 11, psu: 14, case: 15, cooler: 16});
console.log("НЕСОВМЕСТИМАЯ сборка -> предупреждений: " + bad.length);
bad.forEach(m => console.log("  - " + m));
const good = check({cpu: 2, motherboard: 4, ram: 6, gpu: 9, ssd: 11, psu: 13, case: 29, cooler: 16});
console.log("СОВМЕСТИМАЯ сборка -> предупреждений: " + good.length);
const partial = check({cpu: 18, motherboard: 20, ram: 22, gpu: 25});
console.log("НЕПОЛНАЯ сборка -> предупреждений: " + partial.length);
partial.forEach(m => console.log("  - " + m));
const psu = check({cpu: 19, motherboard: 5, ram: 23, gpu: 10, ssd: 11, psu: 14, case: 31, cooler: 33});
console.log("ПЕРЕГРУЗ БП (i7-13700KF + RX 7800 XT + 650W) -> предупреждений: " + psu.length);
psu.forEach(m => console.log("  - " + m));
const ramMismatch = check({cpu: 2, motherboard: 4, ram: 7, gpu: 8, ssd: 11, psu: 13, case: 29, cooler: 16});
console.log("DDR5-плата + DDR4-память -> предупреждений: " + ramMismatch.length);
ramMismatch.forEach(m => console.log("  - " + m));
})();`;
eval(src + test);
