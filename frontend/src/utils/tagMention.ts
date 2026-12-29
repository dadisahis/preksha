export interface TagMention { start: number; end: number; query: string }

export function tagMentionAt(text: string, caret: number): TagMention | null {
  const before = text.slice(0, caret);
  const matches = [...before.matchAll(/(^|[\s(])@/g)];
  const last = matches.at(-1);
  if (!last) return null;
  const start = last.index + last[1].length;
  const query = before.slice(start + 1);
  if (query.length > 60 || /[\n\r@]/.test(query) || /\s$/.test(query)) return null;
  return { start, end: caret, query };
}

export function insertTagMention(text: string, mention: TagMention, name: string): { text: string; caret: number } {
  const inserted = `@${name}${/^\s/.test(text.slice(mention.end)) ? '' : ' '}`;
  return {
    text: text.slice(0, mention.start) + inserted + text.slice(mention.end),
    caret: mention.start + inserted.length,
  };
}
