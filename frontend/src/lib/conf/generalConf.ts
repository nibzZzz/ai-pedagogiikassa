import type { components, paths } from "#lib/api/schema.js";
import createClient from "openapi-fetch";

export const api = createClient<paths>({ baseUrl: 'https://s2apuri.nibz.ddns.net/api/' });
//export const api = createClient<paths>({ baseUrl: 'http://84.250.74.69:8000' });

// Levels that get open reading comprehension questions instead of true/false statements
export type OpenQuestionLevel = components['schemas']['GenerateOpenQuestionsRequest']['level'];
const OPEN_QUESTION_LEVELS: readonly string[] = ['B1', 'B2'] satisfies OpenQuestionLevel[];

export function isOpenQuestionLevel(level: string): level is OpenQuestionLevel {
	return OPEN_QUESTION_LEVELS.includes(level);
}
