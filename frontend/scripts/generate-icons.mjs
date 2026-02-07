import sharp from 'sharp';
import { readFileSync, writeFileSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

const projectRoot = join(__dirname, '..');

// Read the SVG file
const svgBuffer = readFileSync(join(projectRoot, 'public', 'icon.svg'));

async function generateIcons() {
  console.log('Generating favicon and touch icons...');

  try {
    // Generate favicon.ico (32x32)
    await sharp(svgBuffer)
      .resize(32, 32)
      .toFile(join(projectRoot, 'app', 'favicon.ico'));
    console.log('✓ Generated favicon.ico (32x32)');

    // Generate apple-touch-icon.png (180x180)
    await sharp(svgBuffer)
      .resize(180, 180)
      .png()
      .toFile(join(projectRoot, 'app', 'apple-touch-icon.png'));
    console.log('✓ Generated apple-touch-icon.png (180x180)');

    // Generate icon-192.png for PWA
    await sharp(svgBuffer)
      .resize(192, 192)
      .png()
      .toFile(join(projectRoot, 'public', 'icon-192.png'));
    console.log('✓ Generated icon-192.png (192x192)');

    // Generate icon-512.png for PWA
    await sharp(svgBuffer)
      .resize(512, 512)
      .png()
      .toFile(join(projectRoot, 'public', 'icon-512.png'));
    console.log('✓ Generated icon-512.png (512x512)');

    console.log('\n✓ All icons generated successfully!');
  } catch (error) {
    console.error('Error generating icons:', error);
    process.exit(1);
  }
}

generateIcons();
