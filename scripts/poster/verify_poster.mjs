import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

const root = process.cwd();
const out = path.join(root, 'docs', 'poster', 'generated');
const files = {
  landscapeSvg: path.join(out, '星地智调_国赛海报_A1横版_2026-11-29.svg'),
  landscapePng: path.join(out, '星地智调_国赛海报_A1横版_200dpi_2026-11-29.png'),
  portraitSvg: path.join(out, '星地智调_国赛海报_A1竖版_2026-11-29.svg'),
  portraitPng: path.join(out, '星地智调_国赛海报_A1竖版_200dpi_2026-11-29.png'),
};

const failures = [];
for (const [name, file] of Object.entries(files)) {
  if (!fs.existsSync(file)) failures.push(`${name}: missing ${file}`);
}

const requiredText = [
  '星地智调', 'AI+6G', '健康感知通信调度',
  '180', '540/540', '51.15%', '46.54%',
  '未通过准入', '登记合成域', 'IMT-2030',
];
const forbiddenText = [
  '真实卫星性能', '真实6G性能', '在轨部署成功',
  'AI增益已验证', 'XA-202608', '华南师范大学',
];

for (const file of [files.landscapeSvg, files.portraitSvg]) {
  if (!fs.existsSync(file)) continue;
  const svg = fs.readFileSync(file, 'utf8');
  for (const token of requiredText) {
    if (!svg.includes(token)) failures.push(`${path.basename(file)}: missing text ${token}`);
  }
  for (const token of forbiddenText) {
    if (svg.includes(token)) failures.push(`${path.basename(file)}: forbidden text ${token}`);
  }
  if (/(?:[A-Z]:\\|C:\/Users\/|sk-[A-Za-z0-9]+)/i.test(svg)) {
    failures.push(`${path.basename(file)}: contains absolute path or secret-like token`);
  }
  const imageRefs = [...svg.matchAll(/<image[^>]+href="([^"]+)"/g)].map((m) => m[1]);
  if (imageRefs.some((href) => !href.startsWith('data:image/'))) {
    failures.push(`${path.basename(file)}: has non-embedded image reference`);
  }
  if (svg.includes('clip-path="url(#uiClip')) {
    failures.push(`${path.basename(file)}: UI evidence image uses the clipping rule that renders it blank in libvips`);
  }
  if (!svg.includes('data:image/jpeg;base64,')) {
    failures.push(`${path.basename(file)}: missing normalized JPEG platform evidence asset`);
  }
}

async function checkPng(file, expectedWidth, expectedHeight) {
  if (!fs.existsSync(file)) return;
  const meta = await sharp(file).metadata();
  if (meta.width !== expectedWidth || meta.height !== expectedHeight) {
    failures.push(`${path.basename(file)}: ${meta.width}x${meta.height}, expected ${expectedWidth}x${expectedHeight}`);
  }
  if (meta.format !== 'png') failures.push(`${path.basename(file)}: expected PNG, got ${meta.format}`);
}

await checkPng(files.landscapePng, 6622, 4677);
await checkPng(files.portraitPng, 4677, 6622);

if (failures.length) {
  console.error('POSTER_VERIFY_FAILED');
  failures.forEach((failure) => console.error(`- ${failure}`));
  process.exit(1);
}

console.log('POSTER_VERIFY_OK');
console.log('2 SVG masters + 2 A1 200dpi PNG exports passed');

