import {useEffect,useState} from 'react';
export function Connection(){
 const [status,setStatus]=useState('در حال بررسی ارتباط با سرور');
 useEffect(()=>{const controller=new AbortController();fetch('/health/ready/',{signal:controller.signal,cache:'no-store'}).then(async r=>{if(!r.ok||(await r.json()).status!=='ok')throw Error('not ready');setStatus('ارتباط Django و PostgreSQL برقرار است');}).catch(()=>{if(!controller.signal.aborted)setStatus('سرور در دسترس نیست؛ پیش‌نمایش مستقل است');});return()=>controller.abort();},[]);
 return <p role="status" className="banner">{status}</p>;
}
