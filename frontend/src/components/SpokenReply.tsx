import { useEffect, useRef, useState } from 'react';
import { Button, CircularProgress, Tooltip } from '@mui/material';
import VolumeUpRounded from '@mui/icons-material/VolumeUpRounded';
import StopRounded from '@mui/icons-material/StopRounded';
import { apiFetch } from '@/api/api';

export function SpokenReply({ user, text, language }: { user: string; text: string; language: string }) {
  const [status, setStatus] = useState<'idle' | 'loading' | 'playing'>('idle');
  const [error, setError] = useState('');
  const request = useRef<AbortController | null>(null);
  const player = useRef<HTMLAudioElement | null>(null);
  useEffect(() => () => { request.current?.abort(); player.current?.pause(); }, []);
  async function listen() {
    if (status !== 'idle') { request.current?.abort(); player.current?.pause(); setStatus('idle'); return; }
    const controller = new AbortController(); request.current = controller;
    setStatus('loading'); setError('');
    try {
      const response = await apiFetch('/api/users/' + user + '/explore/speech', {
        method: 'POST', signal: controller.signal, headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, language }),
      });
      if (!response.ok) throw new Error('Unable to play this answer. Try again.');
      const body = await response.json() as { chunks: string[] };
      if (!body.chunks.length) throw new Error('No audio returned.');
      if (controller.signal.aborted) return;
      setStatus('playing');
      for (const chunk of body.chunks) {
        if (controller.signal.aborted) break;
        const audio = new Audio('data:audio/wav;base64,' + chunk); player.current = audio;
        await new Promise<void>((resolve, reject) => {
          audio.onended = () => resolve(); audio.onpause = () => resolve();
          audio.onerror = () => reject(new Error('Audio playback failed.'));
          void audio.play().catch(reject);
        });
      }
    } catch (cause) {
      if (!controller.signal.aborted) setError(cause instanceof Error ? cause.message : 'Unable to play answer.');
    } finally { if (request.current === controller) setStatus('idle'); }
  }
  return <Tooltip title={text.length > 1000 ? 'This answer is too long for a spoken response.' : error || 'Listen with Sarvam Bulbul'}>
    <span><Button size="small" aria-label={status === 'idle' ? 'Listen to answer' : 'Stop spoken answer'}
      disabled={text.length > 1000} onClick={() => void listen()}
      startIcon={status === 'loading' ? <CircularProgress size={10} /> : status === 'playing' ? <StopRounded /> : <VolumeUpRounded />}
      sx={{ fontSize: 9, color: 'text.secondary', bgcolor: '#F2F0E9', borderRadius: 9, px: 1, py: .15,
        minWidth: 0, '& .MuiButton-startIcon': { mr: .4 }, '& .MuiSvgIcon-root': { fontSize: 11 } }}>
      {status === 'loading' ? 'Preparing' : status === 'playing' ? 'Stop' : 'Listen'}
    </Button></span>
  </Tooltip>;
}
