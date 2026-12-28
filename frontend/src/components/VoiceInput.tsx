import { useEffect, useRef, useState } from 'react';
import { CircularProgress, IconButton, Tooltip } from '@mui/material';
import StopRoundedIcon from '@mui/icons-material/StopRounded';
import MicRoundedIcon from '@mui/icons-material/MicRounded';
import { apiFetch } from '@/api/api';

interface Props {
  disabled: boolean;
  language: string;
  scriptStyle: 'native' | 'romanized';
  onTranscript: (text: string) => void;
  onBusy: (value: boolean) => void;
  onError: (message: string | null) => void;
}

export function VoiceInput({ disabled, language, scriptStyle, onTranscript, onBusy, onError }: Props) {
  const [phase, setPhase] = useState<'idle' | 'requesting' | 'recording' | 'transcribing'>('idle');
  const setError = onError;
  const recorder = useRef<MediaRecorder | null>(null);
  const stream = useRef<MediaStream | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const upload = useRef<AbortController | null>(null);
  const generation = useRef(0);

  const release = () => {
    clearTimeout(timer.current);
    stream.current?.getTracks().forEach(track => track.stop());
    stream.current = null;
  };
  useEffect(() => () => {
    generation.current += 1;
    if (recorder.current?.state === 'recording') recorder.current.stop();
    release();
    upload.current?.abort();
  }, []);

  const start = async () => {
    const token = ++generation.current;
    setError(null);
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      setError('Microphone input requires a supported browser on localhost or HTTPS.');
      return;
    }
    setPhase('requesting');
    onBusy(true);
    try {
      const input = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (token !== generation.current) {
        input.getTracks().forEach(track => track.stop());
        return;
      }
      stream.current = input;
      const mime = ['audio/webm;codecs=opus', 'audio/mp4', 'audio/ogg;codecs=opus']
        .find(type => MediaRecorder.isTypeSupported(type));
      if (!mime) throw new Error('This browser cannot record a supported audio format.');
      const recording = new MediaRecorder(input, { mimeType: mime });
      recorder.current = recording;
      const chunks: Blob[] = [];
      recording.ondataavailable = event => { if (event.data.size) chunks.push(event.data); };
      recording.onerror = () => {
        generation.current += 1;
        release();
        setPhase('idle');
        onBusy(false);
        setError('Recording failed. Please try again.');
      };
      recording.onstop = async () => {
        release();
        if (token !== generation.current) return;
        setPhase('transcribing');
        const controller = new AbortController();
        upload.current = controller;
        try {
          const blob = new Blob(chunks, { type: mime });
          const query = new URLSearchParams({ language, script_style: scriptStyle });
          const response = await apiFetch('/api/transcriptions?' + query, {
            method: 'POST', headers: { 'Content-Type': mime }, body: blob, signal: controller.signal,
          });
          const data = await response.json();
          if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Transcription failed.');
          if (token === generation.current) onTranscript(data.text);
        } catch (cause) {
          if (token === generation.current && !controller.signal.aborted)
            setError(cause instanceof Error ? cause.message : 'Transcription failed.');
        } finally {
          if (token === generation.current) { setPhase('idle'); onBusy(false); }
        }
      };
      recording.start();
      setPhase('recording');
      timer.current = setTimeout(() => {
        if (recording.state === 'recording') recording.stop();
      }, 25000);
    } catch (cause) {
      release();
      if (token === generation.current) {
        setPhase('idle'); onBusy(false);
        setError(cause instanceof Error ? cause.message : 'Unable to access the microphone.');
      }
    }
  };
  const label = phase === 'recording' ? 'Stop recording' : phase === 'transcribing'
    ? 'Transcribing audio' : phase === 'requesting' ? 'Opening microphone' : 'Record a question';
  return <Tooltip title={label}>
    <span>
      <IconButton type="button" aria-label={label} aria-pressed={phase === 'recording'}
        sx={{ width:32, height:32, p:0, bgcolor:'secondary.light', color:'text.primary',
          '&:hover':{bgcolor:'secondary.main'}, ...(phase==='recording'?{bgcolor:'error.light',color:'error.main'}:{}) }}
        disabled={disabled || phase === 'requesting' || phase === 'transcribing'}
        onClick={() => phase === 'recording' ? recorder.current?.stop() : void start()}>
        {phase === 'requesting' || phase === 'transcribing' ? <CircularProgress size={17} />
          : phase === 'recording' ? <StopRoundedIcon sx={{fontSize:17}} /> : <MicRoundedIcon sx={{fontSize:17}} />}
      </IconButton>
    </span>
  </Tooltip>;
}
