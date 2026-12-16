import { defineConfig } from 'astro/config';
import { satteri } from '@astrojs/markdown-satteri';

export default defineConfig({
  trailingSlash: 'always',
  build: { format: 'directory' },
  // poznámky pod čarou v příbězích a zajímavostech ([^1], reference/pribehy.md): česky místo „Footnotes“
  markdown: { processor: satteri({ features: { gfm: { footnotes: { label: 'Zdroje', backLabel: 'Zpět do textu k odkazu {reference}' } } } }) },
});
