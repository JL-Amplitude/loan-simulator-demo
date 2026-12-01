import {cpSync,existsSync,mkdirSync,writeFileSync} from 'node:fs';
if(!existsSync('dist/index.html'))throw Error('Lancez npm run build avant la publication.');
mkdirSync('docs',{recursive:true});cpSync('dist','docs',{recursive:true});writeFileSync('docs/.nojekyll','');
console.log('Version GitHub Pages preparee dans docs/. Ajoutez et poussez les fichiers avec Git.');
