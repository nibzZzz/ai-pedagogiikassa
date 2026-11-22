import type { paths } from "#lib/api/schema.js";
import createClient from "openapi-fetch";

export const api = createClient<paths>({ baseUrl: 'https://s2apuri.nibz.ddns.net/api/' });
//export const api = createClient<paths>({ baseUrl: 'http://84.250.74.69:8000' });