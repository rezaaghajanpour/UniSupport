import type { Error as ApiError, Login, User, Ticket, TicketCreate } from './types';
export class ApiFailure extends Error { constructor(public status: number, public detail: ApiError | null) { super(detail?.message ?? `HTTP ${status}`); } }
function csrf(): string { const value = document.cookie.split('; ').find(x => x.startsWith('csrftoken=')); if (!value) throw new Error('CSRF cookie missing'); return decodeURIComponent(value.slice(10)); }
export async function request<T>(path: string, method = 'GET', body?: unknown, key?: string): Promise<T> {
 if (!path.startsWith('/') || path.startsWith('//') || path.includes('..') || path.includes('\\')) throw new Error('Invalid API path');
 const headers = new Headers({Accept:'application/json'});
 if (!['GET','HEAD','OPTIONS'].includes(method)) headers.set('X-CSRFToken',csrf());
 if (key) headers.set('Idempotency-Key',key);
 const multipart = body instanceof FormData;
 if (body !== undefined && !multipart) headers.set('Content-Type','application/json');
 const response = await fetch('/api/v1'+path,{method,headers,credentials:'same-origin',redirect:'error',body:body===undefined?undefined:multipart?body:JSON.stringify(body)});
 if (!response.ok) { let detail: ApiError|null=null; try { detail=await response.json(); } catch {} throw new ApiFailure(response.status,detail); }
 if (response.status===204 || response.status===202 && !response.headers.get('content-type')?.includes('json')) return undefined as T;
 return await response.json() as T;
}
export const initCsrf = () => request<void>('/auth/csrf/');
export const login = (data: Login) => request<User>('/auth/login/','POST',data);
export const createTicket = (data: TicketCreate,key: string) => request<Ticket>('/tickets/','POST',data,key);
