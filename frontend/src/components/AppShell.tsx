import { useEffect, useRef, useState, type ReactNode } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  Avatar,
  Box,
  Button,
  ButtonBase,
  Divider,
  Drawer,
  IconButton,
  ListItemIcon,
  LinearProgress,
  Menu,
  MenuItem,
  Stack,
  Tooltip,
  Typography,
  useMediaQuery,
  useTheme,
} from '@mui/material';
import HomeRoundedIcon from '@mui/icons-material/HomeRounded';
import AutoAwesomeRoundedIcon from '@mui/icons-material/AutoAwesomeRounded';
import ExploreOutlinedIcon from '@mui/icons-material/ExploreOutlined';
import PersonRoundedIcon from '@mui/icons-material/PersonRounded';
import ReceiptLongRoundedIcon from '@mui/icons-material/ReceiptLongRounded';
import AddRoundedIcon from '@mui/icons-material/AddRounded';
import CheckRoundedIcon from '@mui/icons-material/CheckRounded';
import PublicRoundedIcon from '@mui/icons-material/PublicRounded';
import KeyboardArrowDownRoundedIcon from '@mui/icons-material/KeyboardArrowDownRounded';
import MenuRoundedIcon from '@mui/icons-material/MenuRounded';
import ChevronLeftRoundedIcon from '@mui/icons-material/ChevronLeftRounded';
import ChevronRightRoundedIcon from '@mui/icons-material/ChevronRightRounded';
import { BrandMark } from '@/components/PrekshaMark';
import { WorkspaceLoader } from '@/components/LoadingStates';
import { useFinancialData } from '@/context/FinancialData';
import { LANGUAGE_OPTIONS } from '@/data/languages';
import { PERSONAS, PERSONA_IDS, type PersonaId } from '@/data/personas';
import { useAppDispatch, useAppSelector } from '@/store';
import { setLanguage, setLanguageMode, setPersona } from '@/store/appSlice';
import { resetConversation, selectThread } from '@/store/conversationSlice';
import { prekshaColors } from '@/theme';
import { formatINR } from '@/utils/format';

const SIDEBAR_WIDTH = 248;
const SIDEBAR_COLLAPSED_WIDTH = 72;

const NAV_ITEMS = [
  { label: 'Home', path: '/', icon: HomeRoundedIcon },
  { label: 'Ask Preksha', path: '/ask', icon: AutoAwesomeRoundedIcon, sparkle: true },
  { label: 'Explore', path: '/explore', icon: ExploreOutlinedIcon },
  { label: 'Transactions', path: '/transactions', icon: ReceiptLongRoundedIcon },
  { label: 'Profile', path: '/profile', icon: PersonRoundedIcon },
];

interface AppShellProps {
  children: ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  const location = useLocation();
  const isAsk = location.pathname === '/ask';
  const isExplore = location.pathname === '/explore';
  const isTransactions = location.pathname.startsWith('/transactions');
  const navigate = useNavigate();
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const dispatch = useAppDispatch();

  const personaId = useAppSelector((s) => s.app.personaId);
  const language = useAppSelector((s) => s.app.language);
  const languageMode = useAppSelector((s) => s.app.languageMode ?? 'auto');
  const threads = useAppSelector((s) => s.conversation.threadsByPersona[personaId]);
  const activeThreadId = useAppSelector((s) => s.conversation.activeThreadIdByPersona[personaId]);

  const { data, loading } = useFinancialData();
  const recentScenario = useAppSelector(s => data ? s.explore.scenarios[data.user.id]?.artifact : null);
  const persona = data?.persona ?? PERSONAS[personaId];
  const shortName = persona.name.split(' ')[0];
  const balanceText =
    data && data.overview.available_balance_paise !== null
      ? formatINR(persona.availableBalance)
      : '—';

  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [personaAnchor, setPersonaAnchor] = useState<null | HTMLElement>(null);
  const [langAnchor, setLangAnchor] = useState<null | HTMLElement>(null);

  const isCollapsed = !isMobile && !sidebarOpen;

  const activeLang = LANGUAGE_OPTIONS.find((l) => l.code === language) ?? LANGUAGE_OPTIONS[0];

  const isActivePath = (path: string) => {
    if (path === '/') return location.pathname === '/';
    return location.pathname.startsWith(path);
  };

  const handleSelectPersona = (id: PersonaId) => {
    dispatch(setPersona(id));
    setPersonaAnchor(null);
  };

  const handleNewChat = () => {
    dispatch(resetConversation(personaId));
    setMobileOpen(false);
    navigate('/ask');
  };

  const handleOpenThread = (threadId: string) => {
    dispatch(selectThread({ personaId, threadId }));
    setMobileOpen(false);
    navigate('/ask');
  };

  const [initialLoadSettled, setInitialLoadSettled] = useState(false);
  useEffect(() => {
    if (!loading) setInitialLoadSettled(true);
  }, [loading]);
  const showWorkspaceLoader = loading && !initialLoadSettled;

  const previousPath = useRef(location.pathname);
  const [routePending, setRoutePending] = useState(false);
  useEffect(() => {
    if (previousPath.current === location.pathname) return;
    previousPath.current = location.pathname;
    setRoutePending(true);
    const timer = window.setTimeout(() => setRoutePending(false), 520);
    return () => window.clearTimeout(timer);
  }, [location.pathname]);

  const sidebarContent = (
    <Box
      sx={{
        display: 'flex',
        flexDirection: 'column',
        height: '100%',
        px: isCollapsed ? 1.25 : 2,
        py: 2.25,
        bgcolor: prekshaColors.pureWhite,
        alignItems: isCollapsed ? 'center' : 'stretch',
      }}
    >
      {/* Top Row: BrandMark + Collapse/Expand + New Button */}
      {isCollapsed ? (
        <Stack spacing={1.5} alignItems="center" mb={2.75}>
          <Tooltip title="Expand sidebar" placement="right">
            <IconButton
              aria-label="Expand sidebar"
              size="small"
              onClick={() => setSidebarOpen(true)}
              sx={{
                border: `1px solid ${prekshaColors.sandBorder}`,
                bgcolor: prekshaColors.warmIvory,
                '&:hover': { bgcolor: prekshaColors.softLavender },
              }}
            >
              <ChevronRightRoundedIcon fontSize="small" />
            </IconButton>
          </Tooltip>
          <Tooltip title="New chat" placement="right">
            <IconButton
              aria-label="New chat"
              onClick={handleNewChat}
              sx={{
                width: 40,
                height: 40,
                bgcolor: prekshaColors.inkBlack,
                color: prekshaColors.pureWhite,
                '&:hover': { bgcolor: '#2B2B29' },
              }}
            >
              <AddRoundedIcon fontSize="small" />
            </IconButton>
          </Tooltip>
        </Stack>
      ) : (
        <Stack direction="row" alignItems="center" justifyContent="space-between" mb={2.75} px={0.5}>
          <Box
            component={Link}
            to="/"
            onClick={() => setMobileOpen(false)}
            aria-label="Preksha Home"
            sx={{ display: 'flex', alignItems: 'center', textDecoration: 'none' }}
          >
            <BrandMark />
          </Box>
          <Stack direction="row" alignItems="center" spacing={0.75}>
            <Button
              variant="contained"
              size="small"
              startIcon={<AddRoundedIcon sx={{ fontSize: 16 }} />}
              onClick={handleNewChat}
              sx={{ px:1.25, py:0.25, minHeight:26, borderRadius:999, fontSize:'0.72rem', minWidth:'auto', '& .MuiButton-startIcon':{mr:0.5} }}
            >
              New
            </Button>
            {!isMobile && (
              <Tooltip title="Collapse sidebar" placement="right">
                <IconButton
                  aria-label="Collapse sidebar"
                  size="small"
                  onClick={() => setSidebarOpen(false)}
                  sx={{
                    border: `1px solid ${prekshaColors.sandBorder}`,
                    '&:hover': { bgcolor: prekshaColors.surfaceLow },
                  }}
                >
                  <ChevronLeftRoundedIcon fontSize="small" />
                </IconButton>
              </Tooltip>
            )}
          </Stack>
        </Stack>
      )}

      {/* Primary Navigation */}
      <Stack spacing={0.5} sx={{ width: isCollapsed ? 'auto' : '100%' }}>
        {NAV_ITEMS.map((item) => {
          const active = isActivePath(item.path);
          const Icon = item.icon;
          const navBtn = (
            <ButtonBase
              key={item.path}
              component={Link}
              to={item.path}
              aria-label={item.label}
              onClick={() => setMobileOpen(false)}
              sx={{
                width: isCollapsed ? 44 : '100%',
                height: isCollapsed ? 44 : 'auto',
                display: 'flex',
                alignItems: 'center',
                justifyContent: isCollapsed ? 'center' : 'flex-start',
                gap: isCollapsed ? 0 : 1.5,
                px: isCollapsed ? 0 : 1.75,
                py: isCollapsed ? 0 : 1.1,
                borderRadius: 9999,
                fontSize: '0.88rem',
                fontWeight: active ? 600 : 500,
                bgcolor: active ? prekshaColors.softLavender : 'transparent',
                color: active ? prekshaColors.inkBlack : prekshaColors.warmGrey,
                transition: 'all 120ms ease-out',
                '&:hover': {
                  bgcolor: active ? prekshaColors.softLavender : prekshaColors.surfaceLow,
                  color: prekshaColors.inkBlack,
                },
              }}
            >
              <Icon
                sx={{
                  fontSize: 17,
                  color: active
                    ? prekshaColors.inkBlack
                    : item.sparkle
                      ? prekshaColors.dustyMauve
                      : prekshaColors.mutedGrey,
                }}
              />
              {!isCollapsed && item.label}
            </ButtonBase>
          );
          return isCollapsed ? (
            <Tooltip key={item.path} title={item.label} placement="right">
              {navBtn}
            </Tooltip>
          ) : (
            navBtn
          );
        })}
      </Stack>

      {!isCollapsed && (
        <>
          <Divider sx={{ my: 2.25 }} />

          {/* Recent Chat History */}
          <Box sx={{ flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column' }}>
            <Typography
              variant="caption"
              sx={{
                px: 1.5,
                mb: 1,
                fontWeight: 600,
                color: prekshaColors.mutedGrey,
                fontSize: '0.74rem',
              }}
            >
              Recent
            </Typography>

            <Stack
              spacing={0.35}
              sx={{
                flex: 1,
                minHeight: 0,
                overflowY: 'auto',
                pr: 0.5,
                '&::-webkit-scrollbar': { width: 4 },
                '&::-webkit-scrollbar-thumb': {
                  backgroundColor: prekshaColors.sandBorder,
                  borderRadius: 9999,
                },
              }}
            >
              {recentScenario && <>
                <Typography variant="caption" sx={{ px: 1.5, mt: .5 }}>Recent simulation</Typography>
                <Button size="small" onClick={() => { setMobileOpen(false); navigate('/explore?scenario=' + recentScenario.id); }}
                  sx={{ justifyContent: 'flex-start', px: 1.5, py: .8, borderRadius: 2, fontSize: 11,
                    bgcolor: isExplore ? prekshaColors.softLavender : 'transparent' }}>
                  {recentScenario.result.request.category.replaceAll('_', ' ')} (-{recentScenario.result.request.percentage}%)
                </Button>
              </>}
              {threads.length === 0 ? (
                <Typography
                  variant="caption"
                  sx={{ px: 1.5, py: 0.75, color: prekshaColors.mutedGrey, fontStyle: 'italic' }}
                >
                  No recent chats yet
                </Typography>
              ) : (
                threads.map((thread) => {
                  const selected =
                    location.pathname.startsWith('/ask') && thread.id === activeThreadId;
                  return (
                    <ButtonBase
                      key={thread.id}
                      onClick={() => handleOpenThread(thread.id)}
                      sx={{
                        width: '100%',
                        justifyContent: 'flex-start',
                        textAlign: 'left',
                        px: 1.5,
                        py: 0.85,
                        borderRadius: 2,
                        bgcolor: selected ? prekshaColors.warmIvory : 'transparent',
                        color: selected ? prekshaColors.inkBlack : prekshaColors.warmGrey,
                        '&:hover': {
                          bgcolor: prekshaColors.warmIvory,
                          color: prekshaColors.inkBlack,
                        },
                      }}
                    >
                      <Typography
                        variant="body2"
                        noWrap
                        sx={{ fontSize: '0.82rem', fontWeight: selected ? 500 : 400 }}
                      >
                        {thread.title}
                      </Typography>
                    </ButtonBase>
                  );
                })
              )}
            </Stack>
          </Box>
        </>
      )}

      {/* Bottom: Language Selector + Persona Account Switcher */}
      <Stack
        spacing={1.25}
        alignItems={isCollapsed ? 'center' : 'stretch'}
        sx={{ pt: 2, mt: 'auto', width: isCollapsed ? 'auto' : '100%' }}
      >
        {isCollapsed ? (
          <Tooltip
            title={`Language: ${languageMode === 'auto' ? 'Auto' : activeLang.label}`}
            placement="right"
          >
            <IconButton
              aria-label="Select language"
              onClick={(e) => setLangAnchor(e.currentTarget)}
              sx={{
                width: 40,
                height: 40,
                bgcolor: prekshaColors.warmIvory,
                border: `1px solid ${prekshaColors.sandBorder}`,
                '&:hover': { borderColor: prekshaColors.dustyMauve },
              }}
            >
              <PublicRoundedIcon sx={{ fontSize: 18, color: prekshaColors.warmGrey }} />
            </IconButton>
          </Tooltip>
        ) : (
          <ButtonBase
            onClick={(e) => setLangAnchor(e.currentTarget)}
            sx={{
              width: '100%',
              display: 'flex',
              alignItems: 'center',
              gap: 1,
              px: 1.5,
              py: 0.85,
              borderRadius: 9999,
              bgcolor: prekshaColors.warmIvory,
              border: `1px solid ${prekshaColors.sandBorder}`,
              fontSize: '0.78rem',
              fontWeight: 500,
              color: prekshaColors.inkBlack,
              '&:hover': { borderColor: prekshaColors.dustyMauve },
            }}
          >
            <PublicRoundedIcon sx={{ fontSize: 16, color: prekshaColors.warmGrey }} />
            <Typography
              variant="caption"
              sx={{ flex: 1, textAlign: 'left', fontWeight: 500, color: prekshaColors.inkBlack }}
            >
              {languageMode === 'auto' ? 'Auto' : activeLang.short}
            </Typography>
            <KeyboardArrowDownRoundedIcon sx={{ fontSize: 16, color: prekshaColors.warmGrey }} />
          </ButtonBase>
        )}

        {isCollapsed ? (
          <Tooltip title={`${shortName} · ${balanceText}`} placement="right">
            <IconButton
              aria-label="Switch profile"
              onClick={(e) => setPersonaAnchor(e.currentTarget)}
              sx={{ p: 0.25 }}
            >
              <Avatar src={persona.avatar} alt={shortName} sx={{ width: 34, height: 34 }} />
            </IconButton>
          </Tooltip>
        ) : (
          <ButtonBase
            onClick={(e) => setPersonaAnchor(e.currentTarget)}
            sx={{
              width: '100%',
              display: 'flex',
              alignItems: 'center',
              gap: 1.25,
              px: 0.75,
              py: 0.65,
              borderRadius: 3,
              textAlign: 'left',
              '&:hover': { bgcolor: prekshaColors.surfaceLow },
            }}
          >
            <Avatar src={persona.avatar} alt={shortName} sx={{ width: 32, height: 32 }} />
            <Box sx={{ flex: 1, minWidth: 0 }}>
              <Typography variant="subtitle2" noWrap sx={{ fontSize: '0.84rem', lineHeight: 1.2 }}>
                {shortName}
              </Typography>
              <Typography className="mono" variant="caption" noWrap sx={{ display: 'block', fontSize: '0.72rem' }}>
                {balanceText}
              </Typography>
            </Box>
          </ButtonBase>
        )}
      </Stack>

      {/* Language Menu */}
      <Menu
        anchorEl={langAnchor}
        open={Boolean(langAnchor)}
        onClose={() => setLangAnchor(null)}
        anchorOrigin={{ vertical: 'top', horizontal: 'left' }}
        transformOrigin={{ vertical: 'bottom', horizontal: 'left' }}
        slotProps={{
          paper: {
            sx: {
              mb: 1,
              borderRadius: 3,
              border: `1px solid ${prekshaColors.sandBorder}`,
              minWidth: 210,
              boxShadow: '0 8px 24px rgba(23,23,23,0.08)',
            },
          },
        }}
      >
        <MenuItem
          onClick={() => {
            dispatch(setLanguageMode('auto'));
            setLangAnchor(null);
          }}
          sx={{ fontSize: '0.85rem', py: 1, gap: 1 }}
        >
          <Typography variant="body2" sx={{ flex: 1 }}>
            Auto - Match my message
          </Typography>
          {languageMode === 'auto' && <CheckRoundedIcon fontSize="small" color="primary" />}
        </MenuItem>
        {LANGUAGE_OPTIONS.map((lang) => (
          <MenuItem
            key={lang.code}
            onClick={() => {
              dispatch(setLanguage(lang.code));
              setLangAnchor(null);
            }}
            sx={{ fontSize: '0.85rem', py: 1, gap: 1 }}
          >
            <Typography variant="body2" sx={{ flex: 1 }}>
              {lang.label}
            </Typography>
            {languageMode === 'selected' && lang.code === language && (
              <CheckRoundedIcon fontSize="small" color="primary" />
            )}
          </MenuItem>
        ))}
      </Menu>

      {/* Persona Menu */}
      <Menu
        anchorEl={personaAnchor}
        open={Boolean(personaAnchor)}
        onClose={() => setPersonaAnchor(null)}
        anchorOrigin={{ vertical: 'top', horizontal: 'left' }}
        transformOrigin={{ vertical: 'bottom', horizontal: 'left' }}
        slotProps={{
          paper: {
            sx: {
              mb: 1,
              borderRadius: 3,
              border: `1px solid ${prekshaColors.sandBorder}`,
              minWidth: 230,
              boxShadow: '0 8px 24px rgba(23,23,23,0.08)',
            },
          },
        }}
      >
        {PERSONA_IDS.map((id) => {
          const p = PERSONAS[id];
          const selected = id === personaId;
          return (
            <MenuItem
              key={id}
              onClick={() => handleSelectPersona(id)}
              sx={{ py: 1.25, gap: 1.25 }}
            >
              <Avatar src={p.avatar} alt={p.name} sx={{ width: 32, height: 32 }} />
              <Box sx={{ flex: 1 }}>
                <Typography variant="subtitle2">{p.name}</Typography>
                <Typography variant="caption" sx={{ display: 'block' }}>
                  {p.role}
                </Typography>
              </Box>
              {selected && (
                <ListItemIcon sx={{ minWidth: 'auto' }}>
                  <CheckRoundedIcon fontSize="small" color="primary" />
                </ListItemIcon>
              )}
            </MenuItem>
          );
        })}
      </Menu>
    </Box>
  );

  return (
    <Box
      sx={{
        display: 'flex',
        height: isAsk || isExplore ? '100dvh' : { xs: 'auto', md: '100vh' },
        minHeight: '100vh',
        overflow: { xs: 'visible', md: 'hidden' },
      }}
    >
      {routePending && <LinearProgress
        aria-label="Loading page"
        sx={{
          position: 'fixed', top: 0,
          left: { xs: 0, md: isCollapsed ? SIDEBAR_COLLAPSED_WIDTH : SIDEBAR_WIDTH },
          width: { xs: '100%', md: isCollapsed ? `calc(100% - ${SIDEBAR_COLLAPSED_WIDTH}px)` : `calc(100% - ${SIDEBAR_WIDTH}px)` },
          height: 3, zIndex: 1400, bgcolor: 'rgba(181,143,183,.18)',
          '& .MuiLinearProgress-bar': { bgcolor: prekshaColors.dustyMauve },
        }}
      />}

      {/* Desktop Collapsible Sidebar (open by default) */}
      {!isMobile && (
        <Box
          component="aside"
          sx={{
            width: isCollapsed ? SIDEBAR_COLLAPSED_WIDTH : SIDEBAR_WIDTH,
            flexShrink: 0,
            height: '100vh',
            overflow: 'hidden',
            borderRight: `1px solid ${prekshaColors.sandBorder}`,
            transition: 'width 200ms cubic-bezier(0.2, 0, 0, 1)',
          }}
        >
          {sidebarContent}
        </Box>
      )}

      {/* Mobile Temporary Drawer */}
      {isMobile && (
        <Drawer
          open={mobileOpen}
          onClose={() => setMobileOpen(false)}
          PaperProps={{ sx: { width: SIDEBAR_WIDTH } }}
        >
          {sidebarContent}
        </Drawer>
      )}

      {/* Main Content Area (scrolls independently & auto-scales with sidebar) */}
      <Box
        sx={{
          flex: 1,
          minWidth: 0,
          height: isAsk || isExplore ? '100dvh' : { xs: 'auto', md: '100vh' },
          overflowY: isExplore ? { xs: 'auto', lg: 'hidden' } : isAsk ? 'hidden' : { xs: 'visible', md: 'auto' },
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        {isMobile && (
          <Stack
            direction="row"
            alignItems="center"
            spacing={1.25}
            sx={{ px: 2, pt: 1.5, pb: 0.5 }}
          >
            <IconButton
              aria-label="Open navigation menu"
              onClick={() => setMobileOpen(true)}
              size="small"
              sx={{
                bgcolor: prekshaColors.pureWhite,
                border: `1px solid ${prekshaColors.sandBorder}`,
              }}
            >
              <MenuRoundedIcon fontSize="small" />
            </IconButton>
            <BrandMark />
          </Stack>
        )}

        <Box
          component="main"
          sx={{
            flex: 1,
            minHeight: isAsk || isExplore ? 0 : undefined,
            display: isAsk || isExplore ? 'flex' : undefined,
            flexDirection: isAsk || isExplore ? 'column' : undefined,
            width: '100%',
            maxWidth: isAsk || isExplore || isTransactions ? '100%' : { xs: '100%', md: '80%' },
            mx: 'auto',
            px: isAsk || isExplore || isTransactions ? 0 : 2,
            py: isAsk || isExplore || isTransactions ? 0 : { xs: 2, md: 3.5 },
          }}
        >
          {showWorkspaceLoader ? <WorkspaceLoader /> : children}
        </Box>

        {!isMobile && !isAsk && !isExplore && (
          <Box component="footer" sx={{ py: 2, mt: 1 }}>
            <Box sx={{ width: '100%', maxWidth: '80%', mx: 'auto', px: 2 }}>
              <Stack direction="row" justifyContent="space-between" alignItems="center">
                <Typography variant="caption">
                  Preksha (प्रेक्षा) · Financial foresight, in your language
                </Typography>
                <Typography variant="caption">
                  Indian languages and English
                </Typography>
              </Stack>
            </Box>
          </Box>
        )}
      </Box>
    </Box>
  );
}
