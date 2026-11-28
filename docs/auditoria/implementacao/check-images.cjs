const path = require('node:path');
const sharp = require(path.resolve(__dirname, '../../../apps/web/node_modules/sharp'));
(async () => {
  const avif = await sharp({create: {width: 4, height: 4, channels: 3, background: '#ff0000'}}).avif().toBuffer();
  const result = await sharp(avif).resize(2, 2).png().toBuffer({resolveWithObject: true});
  if (result.info.width !== 2 || result.info.height !== 2 || result.info.format !== 'png') {
    throw new Error('Unexpected image conversion result');
  }
  console.log(JSON.stringify({sharp: sharp.versions.sharp, avifToPng: 'PASS', width: 2, height: 2}));
})().catch(error => { console.error(error); process.exitCode = 1; });
