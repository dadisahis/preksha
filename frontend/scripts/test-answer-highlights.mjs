import test from 'node:test';
import assert from 'node:assert/strict';
import i18n from '../src/i18n.ts';
import { answerHighlights, spokenAnswer } from '../src/utils/answerPresentation.ts';
import reducer, { addMessage, selectThread, setChartView } from '../src/store/conversationSlice.ts';

test('missing and empty highlights stay absent from text and speech', () => {
  assert.deepEqual(answerHighlights(), []);
  assert.deepEqual(answerHighlights({ highlights: [] }), []);
  assert.equal(spokenAnswer('Summary', { highlights: [] }), 'Summary');
});

test('speech appends supplied highlights in their original order', () => {
  const response = { highlights: ['₹2,000 remains.', 'Spending rose 12%.'] };
  assert.deepEqual(answerHighlights(response), response.highlights);
  assert.equal(spokenAnswer('Summary', response), 'Summary\n₹2,000 remains.\nSpending rose 12%.');
});

test('heading uses the response locale and script style', () => {
  assert.equal(i18n.getFixedT('en')('answer.highlights'), 'Highlights');
  assert.equal(i18n.getFixedT('hi')('answer.highlights'), 'मुख्य बातें');
  assert.equal(i18n.getFixedT('hinglish')('answer.highlights'), 'Khaas baatein');
  for (const locale of ['bn', 'gu', 'kn', 'ml', 'mr', 'od', 'pa', 'ta', 'te']) {
    assert.notEqual(i18n.getFixedT(locale)('answer.highlights'), 'Highlights');
  }
});

test('chart view changes and history restoration retain highlights', () => {
  const response = { id: 'answer-1', answer: 'Summary', highlights: ['First.', 'Second.'] };
  let state = reducer(undefined, addMessage({ personaId: 'meera', message: { id: 'question-1', sender: 'user', text: 'Question' } }));
  state = reducer(state, addMessage({ personaId: 'meera', message: { id: 'answer-1', sender: 'preksha', text: response.answer, response } }));
  const threadId = state.activeThreadIdByPersona.meera;
  state = reducer(state, setChartView({ id: 'answer-1', view: 'bar' }));
  assert.deepEqual(state.messagesByPersona.meera[1].response.highlights, response.highlights);
  state = reducer(state, selectThread({ personaId: 'meera', threadId }));
  assert.deepEqual(state.messagesByPersona.meera[1].response.highlights, response.highlights);
});
