import { defineConfig } from 'vite';
const target = 'http://backend:8000';
export default defineConfig({server:{host:'0.0.0.0',port:5173,strictPort:true,proxy:{'/api':{target,changeOrigin:false},'/health':{target,changeOrigin:false}}}});
