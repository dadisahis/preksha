import type { ConversationResponse, MonthlyScope } from '../api/conversation';

type ScopedMessage = { sender: 'user' | 'preksha'; response?: ConversationResponse };

export function previousScope(messages: readonly ScopedMessage[]): MonthlyScope | null | undefined {
  for (let index = messages.length - 1; index >= 0; index--) {
    const message = messages[index];
    if (message.sender === 'preksha' && message.response) return message.response.scope;
  }
  return undefined;
}
