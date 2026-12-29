const fs=require('fs'),b=require('esbuild')
const bundled=b.buildSync({entryPoints:['web/viewer.mjs'],bundle:true,minify:true,platform:'browser',target:'es2021',format:'iife',write:false,legalComments:'inline'}).outputFiles[0].text
fs.writeFileSync('docs/assets/model.js','/*\n'+fs.readFileSync('web/node_modules/three/LICENSE','utf8')+'*/\n'+bundled)
fs.writeFileSync('docs/Nemo.html','<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>DesktopCorgi</title><meta http-equiv="refresh" content="0;url=./index.html"><a href="./index.html">预览尼莫的动作</a></html>')

