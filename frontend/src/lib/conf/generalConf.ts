import type { paths } from "#lib/api/schema.js";
import createClient from "openapi-fetch";

export const api = createClient<paths>({ baseUrl: 'http://84.git 250.74.69:8000' });