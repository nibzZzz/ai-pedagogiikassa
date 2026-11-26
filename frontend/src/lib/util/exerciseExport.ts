/*
 * Oppilaan tulosteen muodostus
 */
import type { components } from '#lib/api/schema.js';

export type TrueFalseExercise = components['schemas']['TrueFalseExercise'];
export type OpenQuestionExercise = components['schemas']['OpenQuestionExercise'];
export type QuestionType = OpenQuestionExercise['question_type'];

/** The exercises of one level: A levels get true/false statements, B levels open questions. */
export type ExerciseSet =
	| { kind: 'true_false'; items: TrueFalseExercise[] }
	| { kind: 'open'; items: OpenQuestionExercise[] };

export const QUESTION_TYPE_LABELS: Record<QuestionType, string> = {
	cause_effect: 'Syy ja seuraus',
	inference: 'Päätelmä',
	viewpoint: 'Näkökulma'
};

const TITLES: Record<ExerciseSet['kind'], string> = {
	true_false: 'Oikein vai väärin?',
	open: 'Vastaa kysymyksiin'
};
const INSTRUCTIONS: Record<ExerciseSet['kind'], string> = {
	true_false: 'Lue teksti. Onko väite oikein vai väärin? Rastita oikea vaihtoehto.',
	open: 'Lue teksti. Vastaa kysymyksiin omin sanoin.'
};
const ANSWER_LINES = 3; // writing lines under each open question

function escapeHtml(s: string): string {
	return s
		.replaceAll('&', '&amp;')
		.replaceAll('<', '&lt;')
		.replaceAll('>', '&gt;')
		.replaceAll('"', '&quot;');
}

function paragraphs(text: string): string[] {
	return text
		.split(/\n\s*\n/)
		.map((p) => p.trim())
		.filter(Boolean);
}

function exercisesPlainText(set: ExerciseSet): string {
	if (set.kind === 'true_false') {
		return set.items
			.map((e, i) => `${i + 1}. ${e.statement}\n   ☐ Oikein   ☐ Väärin`)
			.join('\n\n');
	}
	const lines = Array(ANSWER_LINES).fill('   ________________________________________').join('\n');
	return set.items.map((e, i) => `${i + 1}. ${e.question}\n${lines}`).join('\n\n');
}

export function studentPlainText(text: string, set: ExerciseSet): string {
	return [
		paragraphs(text).join('\n\n'),
		TITLES[set.kind],
		INSTRUCTIONS[set.kind],
		exercisesPlainText(set)
	].join('\n\n');
}

function exercisesHtml(set: ExerciseSet): string {
	if (set.kind === 'true_false') {
		const cell = 'border:1px solid #999;padding:6px 10px;';
		const rows = set.items
			.map(
				(e, i) => `<tr>
					<td style="${cell}">${i + 1}.</td>
					<td style="${cell}">${escapeHtml(e.statement)}</td>
					<td style="${cell}text-align:center;">☐</td>
					<td style="${cell}text-align:center;">☐</td>
				</tr>`
			)
			.join('');
		return `<table style="border-collapse:collapse;width:100%;">
				<thead><tr>
					<th style="${cell}"></th>
					<th style="${cell}text-align:left;">Väite</th>
					<th style="${cell}">Oikein</th>
					<th style="${cell}">Väärin</th>
				</tr></thead>
				<tbody>${rows}</tbody>
			</table>`;
	}
	// Paragraph borders as writing lines: they survive pasting into Word / Google Docs
	const line = '<p style="margin:0;border-bottom:1px solid #999;line-height:2.2;">&nbsp;</p>';
	const items = set.items
		.map(
			(e) =>
				`<li class="question" style="margin-bottom:1em;">${escapeHtml(e.question)}${line.repeat(ANSWER_LINES)}</li>`
		)
		.join('');
	return `<ol>${items}</ol>`;
}

/** HTML that pastes into Word / Google Docs (true/false as a table, open questions with lines). */
export function studentHtml(text: string, set: ExerciseSet): string {
	return `${paragraphs(text)
		.map((p) => `<p>${escapeHtml(p)}</p>`)
		.join('')}
		<h3>${TITLES[set.kind]}</h3>
		<p>${INSTRUCTIONS[set.kind]}</p>
		${exercisesHtml(set)}`;
}

/** Copies as rich text where supported, otherwise as plain text. */
export async function copyStudentVersion(text: string, set: ExerciseSet): Promise<void> {
	const plain = studentPlainText(text, set);
	if (typeof ClipboardItem !== 'undefined') {
		await navigator.clipboard.write([
			new ClipboardItem({
				'text/plain': new Blob([plain], { type: 'text/plain' }),
				'text/html': new Blob([studentHtml(text, set)], { type: 'text/html' })
			})
		]);
	} else {
		await navigator.clipboard.writeText(plain);
	}
}

/** Prints the student version from a hidden iframe, so the app's own layout isn't printed. */
export function printStudentVersion(text: string, set: ExerciseSet): void {
	const iframe = document.createElement('iframe');
	iframe.style.cssText = 'position:fixed;width:0;height:0;border:0;';
	iframe.srcdoc = `<!doctype html><html lang="fi"><head><meta charset="utf-8">
		<title>Tehtävä</title>
		<style>
			body { font-family: Arial, sans-serif; font-size: 13pt; line-height: 1.6; margin: 2cm; }
			h3 { margin-top: 1.5em; }
			tr, .question { page-break-inside: avoid; }
		</style></head>
		<body>${studentHtml(text, set)}</body></html>`;
	iframe.onload = () => {
		iframe.contentWindow?.print();
		// Printing blocks in most browsers; remove a moment later either way
		setTimeout(() => iframe.remove(), 1000);
	};
	document.body.appendChild(iframe);
}
