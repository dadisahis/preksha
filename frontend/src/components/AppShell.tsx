import { useFinancialData } from '@/context/FinancialData';
import { useState, type ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  Avatar,
  Box,
  ButtonBase,
  Container,
  ListItemIcon,
  Menu,
  MenuItem,
  Stack,
  Typography,
  useMediaQuery,
  useTheme,
} from '@mui/material';
import HomeRoundedIcon from '@mui/icons-material/HomeRounded';
import ChatBubbleOutlineRoundedIcon from '@mui/icons-material/ChatBubbleOutlineRounded';
import ExploreOutlinedIcon from '@mui/icons-material/ExploreOutlined';
import PersonOutlineRoundedIcon from '@mui/icons-material/PersonOutlineRounded';
import CheckRoundedIcon from '@mui/icons-material/CheckRounded';
import { PERSONAS, type LanguageCode, type PersonaId } from '@/data/personas';
import { useAppDispatch, useAppSelector } from '@/store';
import { setLanguage, setPersona } from '@/store/appSlice';
import { prekshaColors } from '@/theme';

const NAV_ITEMS = [
  { label: 'Home', path: '/', icon: HomeRoundedIcon },
  { label: 'Ask Preksha', path: '/ask', icon: ChatBubbleOutlineRoundedIcon },
  { label: 'Explore', path: '/explore', icon: ExploreOutlinedIcon },
  { label: 'Profile', path: '/profile', icon: PersonOutlineRoundedIcon },
];

const LANGUAGES: { code: LanguageCode; label: string }[] = [
  { code: 'EN', label: 'EN' },
  { code: 'HI', label: 'हिं' },
  { code: 'HINGLISH', label: 'Hinglish' },
];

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
  const { data } = useFinancialData();
  const persona = data?.persona ?? PERSONAS[personaId];

  const [personaAnchor, setPersonaAnchor] = useState<null | HTMLElement>(null);

  const handleSelectPersona = (id: PersonaId) => {
    dispatch(setPersona(id));
    setPersonaAnchor(null);
  };

  const isActivePath = (path: string) => {
    if (path === '/') return location.pathname === '/';
    return location.pathname.startsWith(path);
  };

  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        flexDirection: 'column',
        bgcolor: prekshaColors.warmIvory,
        pb: isMobile ? 9 : 0,
      }}
    >
      {/* Top Navigation */}
      <Box
        component="header"
        sx={{
          position: 'sticky',
          top: 0,
          zIndex: 20,
          bgcolor: prekshaColors.warmIvory,
          borderBottom: `1px solid ${prekshaColors.sandBorder}`,
        }}
      >
        <Container maxWidth="xl" sx={{ px: { xs: 2, md: 4 }, py: 1.5 }}>
          <Stack
            direction="row"
            alignItems="center"
            justifyContent="space-between"
            spacing={2}
          >
            {/* Brand */}
            <Box
              component={Link}
              to="/"
              sx={{
                display: 'flex',
                alignItems: 'center',
                gap: 1.5,
                textDecoration: 'none',
                color: 'inherit',
                flexShrink: 0,
              }}
            >
              <Box
                sx={{
                  width: 38,
                  height: 38,
                  borderRadius: '11px',
                  bgcolor: prekshaColors.inkBlack,
                  color: prekshaColors.pureWhite,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontFamily: '"Noto Sans Devanagari", sans-serif',
                  fontWeight: 600,
                  fontSize: '1.1rem',
                }}
              >
                प्र
              </Box>
              <Box sx={{ display: { xs: 'none', sm: 'block' } }}>
                <Stack direction="row" alignItems="baseline" spacing={0.75}>
                  <Typography
                    sx={{
                      fontFamily: '"Bricolage Grotesque", sans-serif',
                      fontWeight: 600,
                      fontSize: '1.05rem',
                      lineHeight: 1.1,
                    }}
                  >
                    Preksha
                  </Typography>
                  <Typography
                    sx={{
                      fontFamily: '"Noto Sans Devanagari", sans-serif',
                      fontSize: '0.75rem',
                      color: prekshaColors.warmGrey,
                    }}
                  >
                    प्रेक्षा
                  </Typography>
                </Stack>
                <Typography
                  variant="caption"
                  sx={{ display: 'block', lineHeight: 1.15, fontSize: '0.68rem' }}
                >
                  Financial foresight, in your language
                </Typography>
              </Box>
            </Box>

            {/* Center Navigation Pill (Desktop) */}
            {!isMobile && (
              <Stack
                direction="row"
                alignItems="center"
                spacing={0.5}
                sx={{
                  bgcolor: prekshaColors.pureWhite,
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
                        px: 2.25,
                        py: 0.85,
                        borderRadius: 9999,
                        fontSize: '0.875rem',
                        fontWeight: 600,
                        transition: 'all 120ms ease-out',
                        bgcolor: active ? prekshaColors.inkBlack : 'transparent',
                        color: active
                          ? prekshaColors.pureWhite
                          : prekshaColors.inkBlack,
                        '&:hover': {
                          bgcolor: active
                            ? prekshaColors.inkBlack
                            : prekshaColors.surfaceLow,
                        },
                      }}
                    >
                      {item.label}
                    </ButtonBase>
                  );
                })}
              </Stack>
            )}

            {/* Right Controls: Language + Persona Switcher */}
            <Stack direction="row" alignItems="center" spacing={1}>
              <Stack
                direction="row"
                alignItems="center"
                sx={{
                  bgcolor: prekshaColors.pureWhite,
                  border: `1px solid ${prekshaColors.sandBorder}`,
                  borderRadius: 9999,
                  p: 0.375,
                }}
              >
                {LANGUAGES.map((lang) => {
                  const active = language === lang.code;
                  return (
                    <ButtonBase
                      key={lang.code}
                      onClick={() => dispatch(setLanguage(lang.code))}
                      sx={{
                        px: { xs: 1, sm: 1.4 },
                        py: 0.5,
                        borderRadius: 9999,
                        fontSize: '0.75rem',
                        fontWeight: 600,
                        bgcolor: active
                          ? prekshaColors.softLavender
                          : 'transparent',
                        color: prekshaColors.inkBlack,
                        transition: 'all 120ms ease-out',
                      }}
                    >
                      {lang.label}
                    </ButtonBase>
                  );
                })}
              </Stack>

              <ButtonBase
                onClick={(e) => setPersonaAnchor(e.currentTarget)}
                sx={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 1,
                  bgcolor: prekshaColors.pureWhite,
                  border: `1px solid ${prekshaColors.sandBorder}`,
                  borderRadius: 9999,
                  pl: 0.5,
                  pr: { xs: 1, sm: 1.75 },
                  py: 0.4,
                  transition: 'all 120ms ease-out',
                  '&:hover': { borderColor: prekshaColors.inkBlack },
                }}
              >
                <Avatar
                  src={persona.avatar}
                  alt={persona.name}
                  sx={{ width: 28, height: 28 }}
                />
                <Typography
                  sx={{
                    fontSize: '0.825rem',
                    fontWeight: 600,
                    display: { xs: 'none', sm: 'block' },
                  }}
                >
                  {persona.name}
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
          </Stack>
        </Container>
      </Box>

      {/* Main Content */}
      <Container
        component="main"
        maxWidth="xl"
        sx={{
          flex: 1,
          px: { xs: 2, md: 4 },
          py: { xs: 2.5, md: 4 },
        }}
      >
        {children}
      </Container>

      {/* Footer (Desktop) */}
      {!isMobile && (
        <Box component="footer" sx={{ py: 2.5, borderTop: `1px solid ${prekshaColors.sandBorder}` }}>
          <Container maxWidth="xl" sx={{ px: 4 }}>
            <Stack direction="row" justifyContent="space-between" alignItems="center">
              <Typography variant="caption">
                Preksha (प्रेक्षा) · Personal financial foresight &amp; conditional projections (demo data)
              </Typography>
              <Typography variant="caption">
                Built for English, हिन्दी &amp; Hinglish
              </Typography>
            </Stack>
          </Container>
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
                  <Typography sx={{ fontSize: '0.68rem', fontWeight: active ? 700 : 500 }}>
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
