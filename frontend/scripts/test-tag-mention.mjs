import test from 'node:test';
import assert from 'node:assert/strict';
import { tagMentionAt, insertTagMention } from '../src/utils/tagMention.ts';

test('finds an @ tag query beside ordinary question text', () => {
  assert.deepEqual(tagMentionAt('How much on @junk', 17), { start: 12, end: 17, query: 'junk' });
  assert.equal(tagMentionAt('mail@example.com', 16), null);
  assert.equal(tagMentionAt('How much on @Junk Food ', 24), null);
});

test('inserts an exact saved tag and leaves the rest of the question intact', () => {
  const original = 'How much on @junk last month?';
  const mention = tagMentionAt(original, 17);
  assert.ok(mention);
  assert.deepEqual(insertTagMention(original, mention, 'Junk Food'), {
    text: 'How much on @Junk Food last month?', caret: 22,
  });
});
