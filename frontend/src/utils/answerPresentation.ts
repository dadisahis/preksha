import type { ConversationResponse } from '../api/conversation';

export function answerHighlights(response?: ConversationResponse): string[] {
  return response?.highlights ?? [];
}

export function spokenAnswer(answer: string, response?: ConversationResponse): string {
  const highlights = answerHighlights(response);
  return highlights.length ? [answer, ...highlights].join('\n') : answer;
}
