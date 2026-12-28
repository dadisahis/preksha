import { FinancialDataProvider } from '@/context/FinancialData';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AppShell } from '@/components/AppShell';
import { HomePage } from '@/pages/HomePage';
import { AskPrekshaPage } from '@/pages/AskPrekshaPage';
import { ExplorePage } from '@/pages/ExplorePage';
import { ProfilePage } from '@/pages/ProfilePage';
import { TransactionsPage } from '@/pages/TransactionsPage';
import { StatementImportPage } from '@/pages/StatementImportPage';

export function App() {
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
