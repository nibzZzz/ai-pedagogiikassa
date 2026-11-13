import { api } from '#lib/conf/generalConf.ts';
import type { PageLoad } from './$types';

// Fetched before the page is rendered (on the server on the first load), so the
// notices are part of the first render instead of appearing after a delay
export const load: PageLoad = async ({ fetch }) => {
	try {
		const { data } = await api.GET('/notices', { fetch });
		return { notices: data ?? null };
	} catch {
		// Backend not running: show the page without the notices
		return { notices: null };
	}
};
