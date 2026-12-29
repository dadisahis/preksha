import test from 'node:test';
import assert from 'node:assert/strict';
import reducer, { addMessage, selectThread, setChartView } from '../src/store/conversationSlice.ts';
import { previousScope } from '../src/utils/conversationScope.ts';

const scope = {
  operation: 'financial_report', category: null, measure: 'net_spending',
  dimension: 'month', ordering: 'group_asc', start_date: '2026-01-01',
  end_date: '2026-12-29', tags: ['client-work', 'food-delivery'],
};

test('next request receives the last answer scope unchanged, including tags', () => {
  const messages = [
    { sender: 'user', text: 'Show my tagged spending' },
    { sender: 'preksha', response: { scope } },
    { sender: 'user', text: 'What about last month?' },
  ];
  assert.strictEqual(previousScope(messages), scope);
  assert.deepEqual(JSON.parse(JSON.stringify({ previous_scope: previousScope(messages) })),
    { previous_scope: scope });
});

test('an answer without a scope does not revive an older tag filter', () => {
  const messages = [
    { sender: 'preksha', response: { scope } },
    { sender: 'preksha', response: { scope: null } },
  ];
  assert.equal(previousScope(messages), null);
  assert.equal(previousScope([...messages, { sender: 'preksha', response: {} }]), undefined);
  assert.equal(previousScope([{ sender: 'user' }]), undefined);
});

test('saved and restored chat keeps scope tags through a chart view change', () => {
  const response = { id: 'answer-1', answer: 'Tagged spending', scope, follow_ups: [] };
  let state = reducer(undefined, addMessage({ personaId: 'meera', message: { id: 'question-1', sender: 'user', text: 'Show tagged spending' } }));
  state = reducer(state, addMessage({ personaId: 'meera', message: { id: 'answer-1', sender: 'preksha', text: response.answer, response } }));
  const threadId = state.activeThreadIdByPersona.meera;
  state = reducer(state, setChartView({ id: 'answer-1-0', view: 'table' }));
  state = reducer(state, selectThread({ personaId: 'meera', threadId }));
  assert.deepEqual(state.messagesByPersona.meera[1].response.scope.tags, scope.tags);
  assert.deepEqual(state.threadsByPersona.meera[0].messages[1].response.scope.tags, scope.tags);
  assert.deepEqual(state.messagesByPersona.meera[1].response.follow_ups, []);
  assert.deepEqual(previousScope(state.messagesByPersona.meera), scope);
});
