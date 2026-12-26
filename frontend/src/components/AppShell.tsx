import { LANGUAGE_OPTIONS } from '@/data/languages';
import { useState, type ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  Avatar,
  Box,
  ButtonBase,
  ListItemIcon,
  Menu,
  MenuItem,
  Stack,
  Typography,
  useMediaQuery,
  useTheme,
} from '@mui/material';
import HomeRoundedIcon from '@mui/icons-material/HomeRounded';
import AutoAwesomeOutlinedIcon from '@mui/icons-material/AutoAwesomeOutlined';
import ExploreOutlinedIcon from '@mui/icons-material/ExploreOutlined';
import PersonOutlineRoundedIcon from '@mui/icons-material/PersonOutlineRounded';
import CheckRoundedIcon from '@mui/icons-material/CheckRounded';
import { BrandMark } from '@/components/PrekshaMark';
import { useFinancialData } from '@/context/FinancialData';
import { PERSONAS, type LanguageCode, type PersonaId } from '@/data/personas';
import { useAppDispatch, useAppSelector } from '@/store';
import { setLanguage, setLanguageMode, setPersona } from '@/store/appSlice';
import { prekshaColors } from '@/theme';

const NAV_ITEMS = [
  { label: 'Home', path: '/', icon: HomeRoundedIcon },
  { label: 'Ask Preksha', path: '/ask', icon: AutoAwesomeOutlinedIcon, sparkle: true },
  { label: 'Explore', path: '/explore', icon: ExploreOutlinedIcon },
  { label: 'Profile', path: '/profile', icon: PersonOutlineRoundedIcon },
];

const LANGUAGE_MENU = LANGUAGE_OPTIONS;

interface AppShellProps {
  children: ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  const location = useLocation();
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const dispatch = useAppDispatch();
  const personaId = useAppSelector((s) => s.app.personaId);
  const language = useAppSelector((s) => s.app.language);
  const languageMode = useAppSelector((s) => s.app.languageMode ?? 'auto');
  const { data } = useFinancialData();
  const persona = data?.persona ?? PERSONAS[personaId];
  const shortName = persona.name.split(' ')[0];

  const [personaAnchor, setPersonaAnchor] = useState<null | HTMLElement>(null);
  const [langAnchor, setLangAnchor] = useState<null | HTMLElement>(null);

  const handleSelectPersona = (id: PersonaId) => {
    dispatch(setPersona(id));
    setPersonaAnchor(null);
  };

  const isActivePath = (path: string) => {
    if (path === '/') return location.pathname === '/';
    return location.pathname.startsWith(path);
  };

  const activeLang = LANGUAGE_MENU.find((l) => l.code === language) ?? LANGUAGE_MENU[0];

  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        flexDirection: 'column',
        pb: isMobile ? 9 : 0,
      }}
    >
      {/* Top Navigation */}
      <Box component="header" sx={{ pt: { xs: 1.5, md: 2 }, pb: 1 }}>
        <Box sx={{ width: '100%', maxWidth: '80%', mx: 'auto', px: { xs: 1, md: 2 } }}>
          <Box
            sx={{
              display: 'grid',
              gridTemplateColumns: { xs: '1fr auto', md: '1fr auto 1fr' },
              alignItems: 'center',
              gap: 2,
            }}
          >
            {/* Brand mark */}
            <Box
              component={Link}
              to="/"
              aria-label="Preksha Home"
              sx={{
                display: 'flex',
                alignItems: 'center',
                gap: 1.25,
                textDecoration: 'none',
                color: 'inherit',
                justifySelf: 'start',
              }}
            >
              <BrandMark />
            </Box>

            {/* Center Navigation Pill (Desktop) */}
            {!isMobile && (
              <Stack
                direction="row"
                alignItems="center"
                spacing={0.5}
                sx={{
                  justifySelf: 'center',
                  bgcolor: 'rgba(255,255,255,0.88)',
                  border: `1px solid ${prekshaColors.sandBorder}`,
                  borderRadius: 9999,
                  p: 0.5,
                }}
              >
                {NAV_ITEMS.map((item) => {
                  const active = isActivePath(item.path);
                  return (
                    <ButtonBase
                      key={item.path}
                      component={Link}
                      to={item.path}
                      sx={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: 0.75,
                        px: 2.25,
                        py: 0.75,
                        borderRadius: 9999,
                        fontSize: '0.86rem',
                        fontWeight: active ? 600 : 500,
                        transition: 'all 120ms ease-out',
                        bgcolor: active ? prekshaColors.softLavender : 'transparent',
                        border: active
                          ? `1px solid ${prekshaColors.lavenderBorder}`
                          : '1px solid transparent',
                        color: prekshaColors.inkBlack,
                        '&:hover': {
                          bgcolor: active
                            ? prekshaColors.softLavender
                            : prekshaColors.surfaceLow,
                        },
                      }}
                    >
                      {item.sparkle && (
                        <AutoAwesomeOutlinedIcon
                          sx={{
                            fontSize: 15,
                            color: active
                              ? prekshaColors.inkBlack
                              : prekshaColors.dustyMauve,
                          }}
                        />
                      )}
                      {item.label}
                    </ButtonBase>
                  );
                })}
              </Stack>
            )}

            {/* Right Controls: Language + Persona Switcher */}
            <Stack direction="row" alignItems="center" spacing={1} sx={{ justifySelf: 'end' }}>
              <ButtonBase
                onClick={(e) => setLangAnchor(e.currentTarget)}
                sx={{
                  px: 1.75,
                  py: 0.7,
                  borderRadius: 9999,
                  bgcolor: 'rgba(255,255,255,0.9)',
                  border: `1px solid ${prekshaColors.sandBorder}`,
                  fontSize: '0.78rem',
                  fontWeight: 500,
                  color: prekshaColors.inkBlack,
                  '&:hover': { borderColor: prekshaColors.dustyMauve },
                }}
              >
                {languageMode === 'auto' ? 'Auto' : activeLang.short}
              </ButtonBase>

              <Menu
                anchorEl={langAnchor}
                open={Boolean(langAnchor)}
                onClose={() => setLangAnchor(null)}
                slotProps={{
                  paper: {
                    sx: {
                      mt: 1,
                      borderRadius: 3,
                      border: `1px solid ${prekshaColors.sandBorder}`,
                      minWidth: 165,
                      boxShadow: '0 8px 24px rgba(23,23,23,0.08)',
                    },
                  },
                }}
              >
                <MenuItem onClick={() => {
                  dispatch(setLanguageMode('auto'));
                  setLangAnchor(null);
                }} sx={{ fontSize: '0.85rem', py: 1, gap: 1 }}>
                  <Typography variant="body2" sx={{ flex: 1 }}>Auto - Match my message</Typography>
                  {languageMode === 'auto' && <CheckRoundedIcon fontSize="small" color="primary" />}
                </MenuItem>
                {LANGUAGE_MENU.map((lang) => (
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

              <ButtonBase
                onClick={(e) => setPersonaAnchor(e.currentTarget)}
                sx={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 1,
                  bgcolor: 'rgba(255,255,255,0.9)',
                  border: `1px solid ${prekshaColors.sandBorder}`,
                  borderRadius: 9999,
                  pl: 0.5,
                  pr: { xs: 1, sm: 1.75 },
                  py: 0.4,
                  transition: 'all 120ms ease-out',
                  '&:hover': { borderColor: prekshaColors.dustyMauve },
                }}
              >
                <Avatar
                  src={persona.avatar}
                  alt={shortName}
                  sx={{ width: 26, height: 26 }}
                />
                <Typography
                  sx={{
                    fontSize: '0.82rem',
                    fontWeight: 500,
                    display: { xs: 'none', sm: 'block' },
                  }}
                >
                  {shortName}
                </Typography>
              </ButtonBase>

              <Menu
                anchorEl={personaAnchor}
                open={Boolean(personaAnchor)}
                onClose={() => setPersonaAnchor(null)}
                slotProps={{
                  paper: {
                    sx: {
                      mt: 1,
                      borderRadius: 3,
                      border: `1px solid ${prekshaColors.sandBorder}`,
                      minWidth: 230,
                      boxShadow: '0 8px 24px rgba(23,23,23,0.08)',
                    },
                  },
                }}
              >
                {(['ananya', 'ramesh'] as PersonaId[]).map((id) => {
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
            </Stack>
          </Box>
        </Box>
      </Box>

      {/* Main Content */}
      <Box
        component="main"
        sx={{
          flex: 1,
          width: '100%',
          maxWidth: '80%',
          mx: 'auto',
          px: { xs: 1, md: 2 },
          py: { xs: 2, md: 3 },
        }}
      >
        {children}
      </Box>

      {/* Footer (Desktop) */}
      {!isMobile && (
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

      {/* Mobile Bottom Navigation */}
      {isMobile && (
        <Box
          component="nav"
          sx={{
            position: 'fixed',
            bottom: 0,
            left: 0,
            right: 0,
            zIndex: 30,
            bgcolor: prekshaColors.pureWhite,
            borderTop: `1px solid ${prekshaColors.sandBorder}`,
            px: 1,
            py: 0.75,
          }}
        >
          <Stack direction="row" justifyContent="space-around">
            {NAV_ITEMS.map((item) => {
              const active = isActivePath(item.path);
              const Icon = item.icon;
              return (
                <ButtonBase
                  key={item.path}
                  component={Link}
                  to={item.path}
                  sx={{
                    flex: 1,
                    flexDirection: 'column',
                    gap: 0.25,
                    py: 0.5,
                    borderRadius: 2,
                    color: active ? prekshaColors.inkBlack : prekshaColors.warmGrey,
                  }}
                >
                  <Icon fontSize="small" />
                  <Typography sx={{ fontSize: '0.68rem', fontWeight: active ? 600 : 500 }}>
                    {item.label}
                  </Typography>
                </ButtonBase>
              );
            })}
          </Stack>
        </Box>
      )}
    </Box>
  );
}
