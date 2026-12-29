import { FinancialDataProvider } from '@/context/FinancialData';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AppShell } from '@/components/AppShell';
import { HomePage } from '@/pages/HomePage';
import { AskPrekshaPage } from '@/pages/AskPrekshaPage';
import { ExplorePage } from '@/pages/ExplorePage';
import { ProfilePage } from '@/pages/ProfilePage';
import { TransactionsPage } from '@/pages/TransactionsPage';
import { StatementImportPage } from '@/pages/StatementImportPage';
import { useEffect } from 'react';
import { useAppSelector } from '@/store';
import { LANGUAGE_OPTIONS } from '@/data/languages';
import { setFrontendLocale } from '@/i18n';
import { PERSONAS } from '@/data/personas';

export function App() {
  const language = useAppSelector(state => state.app.language);
  const languageMode = useAppSelector(state => state.app.languageMode);
  const personaId = useAppSelector(state => state.app.personaId);
  useEffect(() => {
    const persona = PERSONAS[personaId];
    const selected = languageMode === 'selected'
      ? LANGUAGE_OPTIONS.find(option => option.code === language)
      : LANGUAGE_OPTIONS.find(option => option.code === persona.languageOrder[0]) ?? LANGUAGE_OPTIONS[0];
    setFrontendLocale(
      languageMode === 'selected' ? selected?.locale ?? 'en-IN' : 'en-IN',
      languageMode === 'selected' ? selected?.scriptStyle ?? 'native' : 'native',
    );
  }, [language, languageMode, personaId]);
  return (
    <FinancialDataProvider>
      <BrowserRouter>
      <AppShell>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/ask" element={<AskPrekshaPage />} />
          <Route path="/explore" element={<ExplorePage />} />
          <Route path="/transactions" element={<TransactionsPage />} />
          <Route path="/transactions/upload" element={<StatementImportPage />} />
          <Route path="/transactions/import/:jobId" element={<StatementImportPage />} />
          <Route path="/profile" element={<ProfilePage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AppShell>
      </BrowserRouter>
    </FinancialDataProvider>
  );
}
