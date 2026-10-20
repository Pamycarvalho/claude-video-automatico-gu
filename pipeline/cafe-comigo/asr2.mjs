import {pipeline, env} from '@huggingface/transformers';
import fs from 'fs';
const W=process.argv[2];
env.allowRemoteModels=false; env.localModelPath=W+'/models/ws/package/models/';
const asr=await pipeline('automatic-speech-recognition','Xenova/whisper-small',{dtype:'q8'});
for (const [n,off] of [['A',0],['B',22],['C',44]]){
 const buf=fs.readFileSync(W+`/seg${n}.f32`);
 const audio=new Float32Array(buf.buffer,buf.byteOffset,buf.length/4);
 const out=await asr(audio,{language:'portuguese',task:'transcribe',return_timestamps:'word'});
 out.chunks.forEach(c=>{c.timestamp=c.timestamp.map(t=>t==null?null:+(t+off).toFixed(2))});
 fs.writeFileSync(W+`/asr_seg${n}.json`,JSON.stringify(out));
 console.log('==',n,out.text);
}
