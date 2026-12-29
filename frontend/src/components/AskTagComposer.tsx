import { useEffect, useId, useRef, useState, type KeyboardEvent } from 'react';
import { Box, ButtonBase, InputBase, Typography } from '@mui/material';
import LocalOfferOutlinedIcon from '@mui/icons-material/LocalOfferOutlined';
import { getTransactionTags, type TransactionTag } from '@/api/transactions';
import { insertTagMention, tagMentionAt, type TagMention } from '@/utils/tagMention';
import { prekshaColors as c } from '@/theme';

export function AskTagComposer({ user, value, onChange, disabled, openAbove = true }: {
  user: string; value: string; onChange: (value: string) => void; disabled: boolean; openAbove?: boolean;
}) {
  const input = useRef<HTMLInputElement | null>(null);
  const listId = useId();
  const [mention, setMention] = useState<TagMention | null>(null);
  const [tags, setTags] = useState<TransactionTag[]>([]);
  const [loadedFor, setLoadedFor] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [problem, setProblem] = useState(false);
  const [active, setActive] = useState(0);

  useEffect(() => {
    setTags([]); setLoadedFor(null); setMention(null); setProblem(false);
  }, [user]);

  useEffect(() => {
    if (!mention || loadedFor === user) return;
    const controller = new AbortController();
    setLoading(true); setProblem(false);
    void getTransactionTags(user, controller.signal).then(items => {
      if (!controller.signal.aborted) { setTags(items); setLoadedFor(user); }
    }).catch(() => {
      if (!controller.signal.aborted) setProblem(true);
    }).finally(() => {
      if (!controller.signal.aborted) setLoading(false);
    });
    return () => controller.abort();
  }, [Boolean(mention), user, loadedFor]);

  const query = mention?.query.trim().toLocaleLowerCase() ?? '';
  const suggestions = tags.filter(tag => tag.name.toLocaleLowerCase().includes(query)).slice(0, 8);
  const open = Boolean(mention) && !disabled;

  function choose(tag: TransactionTag) {
    if (!mention) return;
    const next = insertTagMention(value, mention, tag.name);
    onChange(next.text);
    setMention(null);
    requestAnimationFrame(() => { input.current?.focus(); input.current?.setSelectionRange(next.caret, next.caret); });
  }

  function keyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (!open) return;
    if (event.key === 'Escape') { event.preventDefault(); setMention(null); return; }
    if (!suggestions.length) return;
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      event.preventDefault();
      setActive(index => (index + (event.key === 'ArrowDown' ? 1 : -1) + suggestions.length) % suggestions.length);
    } else if (event.key === 'Enter') {
      event.preventDefault(); choose(suggestions[Math.min(active, suggestions.length - 1)]);
    }
  }

  return <Box sx={{ position: 'relative', flex: 1, minWidth: 0 }}>
    <InputBase fullWidth value={value} inputRef={input} disabled={disabled}
      onChange={event => {
        onChange(event.target.value);
        setMention(tagMentionAt(event.target.value, event.target.selectionStart ?? event.target.value.length));
        setActive(0);
      }}
      onClick={() => setMention(tagMentionAt(value, input.current?.selectionStart ?? value.length))}
      onBlur={() => setMention(null)} onKeyDown={keyDown}
      placeholder="Ask about your spending…" inputProps={{ 'aria-label': 'Question', maxLength: 2000,
        'aria-autocomplete': 'list', 'aria-expanded': open, 'aria-controls': open ? listId : undefined,
        'aria-activedescendant': open && suggestions.length ? `${listId}-${Math.min(active, suggestions.length - 1)}` : undefined }} />
    {open && <Box id={listId} role="listbox" aria-label="Saved transaction tags"
      sx={{ position: 'absolute', ...(openAbove ? { bottom: 'calc(100% + 12px)' } : { top: 'calc(100% + 12px)' }),
        left: 0, width: 'min(360px, 85vw)',
        maxHeight: 260, overflowY: 'auto', p: .7, zIndex: 8, bgcolor: c.pureWhite,
        border: `1px solid ${c.lavenderBorder}`, borderRadius: 2.5, boxShadow: '0 12px 34px rgba(31,25,32,.14)' }}>
      <Typography sx={{ px: .7, pb: .5, fontSize: 10.5, color: c.warmGrey }}>Use a saved tag in your question</Typography>
      {loading ? <Typography sx={{ px: .7, py: .8, fontSize: 11 }}>Loading tags…</Typography>
        : problem ? <Typography sx={{ px: .7, py: .8, fontSize: 11 }}>Could not load tags. Type @ again to retry.</Typography>
        : !suggestions.length ? <Typography sx={{ px: .7, py: .8, fontSize: 11 }}>{tags.length ? 'No matching tags' : 'No saved tags yet'}</Typography>
        : suggestions.map((tag, index) => <ButtonBase key={tag.id} id={`${listId}-${index}`} role="option"
          aria-selected={index === active} onMouseDown={event => event.preventDefault()} onClick={() => choose(tag)}
          sx={{ width: '100%', display: 'flex', gap: .8, textAlign: 'left', alignItems: 'center', px: .8, py: .6,
            borderRadius: 1.5, bgcolor: index === active ? c.softLavender : 'transparent',
            '&:hover': { bgcolor: c.softLavender } }}>
          <LocalOfferOutlinedIcon sx={{ fontSize: 14, color: c.dustyMauve }} />
          <Box sx={{ minWidth: 0 }}><Typography sx={{ fontSize: 11.5, fontWeight: 600 }}>@{tag.name}</Typography>
            {tag.description && <Typography noWrap sx={{ fontSize: 10, color: c.warmGrey }}>{tag.description}</Typography>}</Box>
        </ButtonBase>)}
    </Box>}
  </Box>;
}
