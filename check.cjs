// 先运行 python predict.py，再执行 node check.cjs
const fs=require('fs'),assert=require('node:assert/strict')
process.chdir(__dirname)
const js=fs.readFileSync('lab.html','utf8').split('<script id="core">')[1].split('</script>')[0]
const run=Function(js+';return run')()
const rows=fs.readFileSync('results.csv','utf8').trim().split(/\r?\n/).slice(1)
assert.equal(rows.length,408)
const counts={AB:1,BA:7,same:13,strongN:1,weakT:7,strongT:7}
let n=0
for(const line of rows){
 const [kind,m,bits,size,initial,total,hit,miss,rate]=line.split(',')
 const x=run(+m,kind==='BA'?'BA':'AB',kind==='same',+initial,+bits,+size)
 assert.equal(x.hit,+hit)
 assert.equal(x.hit+Number(miss),4096)
 assert.equal(100*x.hit/4096,+rate)
 if(+bits===2){
  const shared=+size===64?+m:0
  assert.equal(x.hit,16*((16-shared)*14+shared*counts[kind]))
  n++
 }
 if(+bits===1 && +size===128)assert.equal(x.hit,3072)
}
const summary='Node '+process.version+'\nPASS Python / JavaScript: '+rows.length+' rows\nPASS 2-bit manual count model: '+n+' rows\nPASS 1-bit, 128 entries: 102 rows\n'
console.log(summary);fs.writeFileSync('checks.txt',summary)
