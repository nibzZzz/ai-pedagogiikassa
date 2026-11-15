/*
 * Oppilaan tulosteen muodostus
 */
import type { components } from '#lib/api/schema.js';

export type TrueFalseExercise = components['schemas']['TrueFalseExercise'];

const TF_TITLE = 'Oikein vai väärin?';
const TF_INSTRUCTION = 'Lue teksti. Onko väite oikein vai väärin? Rastita oikea vaihtoehto.';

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

export function studentPlainText(text: string, exercises: TrueFalseExercise[]): string {
	const items = exercises.map((e, i) => `${i + 1}. ${e.statement}\n   ☐ Oikein   ☐ Väärin`);
	return [paragraphs(text).join('\n\n'), TF_TITLE, TF_INSTRUCTION, items.join('\n\n')].join('\n\n');
}

/** HTML that pastes into Word / Google Docs as a table. */
export function studentHtml(text: string, exercises: TrueFalseExercise[]): string {
	const cell = 'border:1px solid #999;padding:6px 10px;';
	const rows = exercises
		.map(
			(e, i) => `<tr>
				<td style="${cell}">${i + 1}.</td>
				<td style="${cell}">${escapeHtml(e.statement)}</td>
				<td style="${cell}text-align:center;">☐</td>
				<td style="${cell}text-align:center;">☐</td>
			</tr>`
		)
		.join('');
	return `${paragraphs(text)
		.map((p) => `<p>${escapeHtml(p)}</p>`)
		.join('')}
		<h3>${TF_TITLE}</h3>
		<p>${TF_INSTRUCTION}</p>
		<table style="border-collapse:collapse;width:100%;">
			<thead><tr>
				<th style="${cell}"></th>
				<th style="${cell}text-align:left;">Väite</th>
				<th style="${cell}">Oikein</th>
				<th style="${cell}">Väärin</th>
			</tr></thead>
			<tbody>${rows}</tbody>
		</table>`;
}

/** Copies as rich text (table) where supported, otherwise as plain text. */
export async function copyStudentVersion(text: string, exercises: TrueFalseExercise[]): Promise<void> {
	const plain = studentPlainText(text, exercises);
	if (typeof ClipboardItem !== 'undefined') {
		await navigator.clipboard.write([
			new ClipboardItem({
				'text/plain': new Blob([plain], { type: 'text/plain' }),
				'text/html': new Blob([studentHtml(text, exercises)], { type: 'text/html' })
			})
		]);
	} else {
		await navigator.clipboard.writeText(plain);
	}
}

/** Prints the student version from a hidden iframe, so the app's own layout isn't printed. */
export function printStudentVersion(text: string, exercises: TrueFalseExercise[]): void {
	const iframe = document.createElement('iframe');
	iframe.style.cssText = 'position:fixed;width:0;height:0;border:0;';
	iframe.srcdoc = `<!doctype html><html lang="fi"><head><meta charset="utf-8">
		<title>Tehtävä</title>
		<style>
			body { font-family: Arial, sans-serif; font-size: 13pt; line-height: 1.6; margin: 2cm; }
			h3 { margin-top: 1.5em; }
			tr { page-break-inside: avoid; }
		</style></head>
		<body>${studentHtml(text, exercises)}</body></html>`;
	iframe.onload = () => {
		iframe.contentWindow?.print();
		// Printing blocks in most browsers; remove a moment later either way
		setTimeout(() => iframe.remove(), 1000);
	};
	document.body.appendChild(iframe);
}
