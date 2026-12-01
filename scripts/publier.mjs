import {cpSync,existsSync,mkdirSync,writeFileSync,rmSync} from 'node:fs';
if(!existsSync('dist/index.html'))throw Error('Lancez npm run build avant la publication.');
rmSync('docs/assets',{recursive:true,force:true});
mkdirSync('docs',{recursive:true});cpSync('dist','docs',{recursive:true});writeFileSync('docs/.nojekyll','');
console.log('Version GitHub Pages preparee dans docs/. Ajoutez et poussez les fichiers avec Git.');
