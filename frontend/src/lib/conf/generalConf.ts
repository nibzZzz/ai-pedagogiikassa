import type { paths } from "#lib/api/schema.js";
import createClient from "openapi-fetch";

export const api = createClient<paths>({ baseUrl: 'http://localhost:8000' });