import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

const en = {
  explore: {
    activePersona: 'Active persona',
    accountsSynced: 'accounts synced',
    lookAhead: 'Look Ahead',
    customLookBack: 'Custom Look Back',
    title: 'Explore scenarios',
    subtitle: 'Pick an experiment grounded in your recent financial history, or describe your own.',
    placeholder: 'Describe a scenario to test (e.g., What if I cut subscriptions by 30%?)',
    futurePlaceholder: 'What decision are you planning? Add its dates and cost next.',
    all: 'All scenarios',
    past: 'Look Back · Past',
    future: 'Look Ahead · Future',
    prepareError: 'Unable to prepare suggestions.',
    lookAheadPrepareError: 'Unable to prepare Look Ahead suggestions.',
    lookBackSourceModel: 'Suggested by Preksha from your recorded spending',
    lookBackSourceFallback: 'Data-based suggestions · AI suggestions are temporarily unavailable',
    lookBackSourceHistory: 'Your recent history',
    recordedSpending: 'Recorded net spending',
    purchases: 'purchases',
    reduction: 'reduction',
    accounts: 'accounts',
    tryScenario: 'Try this scenario',
    preparing: 'Preparing…',
    setupScenario: 'Set up scenario',
    horizon: '{{days}}-day horizon',
    noScenario: 'No supported scenario found',
    noScenarioDescription: 'Use the scenario description or custom controls to start an experiment.',
    retry: 'Retry',
    footnote: 'Simulations preserve original transactions. Look Ahead uses recorded plans and amounts you confirm.',
  },
  lookAheadTitle: {
    income_delay: 'What if an expected payment arrives later?',
    purchase_postponement: 'What if I moved a planned purchase?',
    subscription_pause: 'What if I paused a subscription?',
    spending_reduction: 'What if discretionary spending was lower?',
    cash_buffer: 'How can I protect cash for upcoming costs?',
  },
  lookBackTitle: {
    food_delivery: 'What if I spent {{percentage}}% less on food delivery?',
    dining_out: 'What if I spent {{percentage}}% less on dining out?',
    discretionary: 'What if I spent {{percentage}}% less on discretionary purchases?',
    subscriptions: 'What if I spent {{percentage}}% less on subscriptions?',
    travel: 'What if I spent {{percentage}}% less on travel?',
    shopping: 'What if I spent {{percentage}}% less on shopping?',
    cabs: 'What if I spent {{percentage}}% less on cabs?',
    personal_care: 'What if I spent {{percentage}}% less on personal care?',
    fuel: 'What if I spent {{percentage}}% less on fuel?',
  },
};

const hi = {
  explore: {
    activePersona: 'सक्रिय व्यक्ति', accountsSynced: 'खाते जुड़े हैं',
    lookAhead: 'आगे देखें', customLookBack: 'कस्टम पिछला विश्लेषण',
    title: 'परिदृश्य देखें', subtitle: 'अपने हाल के वित्तीय रिकॉर्ड पर आधारित प्रयोग चुनें या अपना खुद का बताएं।',
    placeholder: 'टेस्ट करने के लिए परिदृश्य लिखें (जैसे सदस्यता 30% कम करें)',
    futurePlaceholder: 'आप कौन सा निर्णय आज़मा रहे हैं? तारीख और लागत लिखें।',
    all: 'सभी परिदृश्य', past: 'पिछला विश्लेषण', future: 'आगे का विश्लेषण',
    prepareError: 'सुझाव तैयार नहीं हो सके।', lookAheadPrepareError: 'आगे के सुझाव तैयार नहीं हो सके।',
    lookBackSourceModel: 'Preksha ने आपके रिकॉर्ड किए गए खर्च के आधार पर सुझाया',
    lookBackSourceFallback: 'डेटा-आधारित सुझाव · AI सुझाव अभी उपलब्ध नहीं',
    lookBackSourceHistory: 'आपका हाल का रिकॉर्ड',
    recordedSpending: 'रिकॉर्ड किया गया शुद्ध खर्च', purchases: 'खरीदारी',
    reduction: 'कमी', accounts: 'खाते', tryScenario: 'यह परिदृश्य आज़माएं',
    preparing: 'तैयार हो रहा है…', setupScenario: 'परिदृश्य सेट करें',
    horizon: '{{days}}-दिन की अवधि', noScenario: 'कोई उपयुक्त परिदृश्य नहीं मिला',
    noScenarioDescription: 'कोई प्रयोग शुरू करने के लिए परिदृश्य विवरण या कस्टम विकल्प उपयोग करें।',
    retry: 'फिर कोशिश करें',
    footnote: 'अनुमान मूल लेनदेन नहीं बदलते। आगे के परिदृश्य में आपके पुष्टि किए गए नियोजित लेनदेन और राशि का उपयोग होता है।',
  },
  lookAheadTitle: {
    income_delay: 'अगर आय बाद में मिले तो क्या होगा?',
    purchase_postponement: 'अगर मैं खरीदी टाल दूं तो क्या होगा?',
    subscription_pause: 'अगर मैं सदस्यता रोक दूं तो क्या होगा?',
    spending_reduction: 'अगर ऐच्छिक खर्च कम हो जाए तो क्या होगा?',
    cash_buffer: 'आने वाली लागतों के लिए नकदी कैसे सुरक्षित रखूं?',
  },
  lookBackTitle: {
    food_delivery: 'अगर मैं खाना डिलीवरी पर {{percentage}}% कम खर्च करूं तो?',
    dining_out: 'अगर मैं बाहर खाना खाने पर {{percentage}}% कम खर्च करूं तो?',
    discretionary: 'अगर मैं ऐच्छिक खरीद पर {{percentage}}% कम खर्च करूं तो?',
    subscriptions: 'अगर मैं सदस्यता पर {{percentage}}% कम खर्च करूं तो?',
    travel: 'अगर मैं यात्रा पर {{percentage}}% कम खर्च करूं तो?',
    shopping: 'अगर मैं खरीदारी पर {{percentage}}% कम खर्च करूं तो?',
    cabs: 'अगर मैं कैब पर {{percentage}}% कम खर्च करूं तो?',
    personal_care: 'अगर मैं निजी देखभाल पर {{percentage}}% कम खर्च करूं तो?',
    fuel: 'अगर मैं ईंधन पर {{percentage}}% कम खर्च करूं तो?',
  },
};

const hinglish = {
  explore: {
    ...hi.explore,
    activePersona: 'Active persona', lookAhead: 'Look Ahead', customLookBack: 'Custom Look Back',
    title: 'Explore scenarios', subtitle: 'Recent financial history ke basis par experiment choose karein, ya apna scenario likhein.',
    placeholder: 'Scenario likhein (e.g., What if subscriptions 30% kam karein?)',
    all: 'All scenarios', past: 'Look Back · Past', future: 'Look Ahead · Future',
  },
  lookAheadTitle: {
    income_delay: 'Agar payment late aaye to kya hoga?',
    purchase_postponement: 'Agar planned purchase postpone karu to kya hoga?',
    subscription_pause: 'Agar subscription pause karu to kya hoga?',
    spending_reduction: 'Agar discretionary spending kam ho to kya hoga?',
    cash_buffer: 'Upcoming costs ke liye cash buffer kaise rakhu?',
  },
  lookBackTitle: {
    food_delivery: 'Agar main food delivery par {{percentage}}% kam kharch karu to?',
    dining_out: 'Agar main dining out par {{percentage}}% kam kharch karu to?',
    discretionary: 'Agar main discretionary purchases par {{percentage}}% kam kharch karu to?',
    subscriptions: 'Agar main subscriptions par {{percentage}}% kam kharch karu to?',
    travel: 'Agar main travel par {{percentage}}% kam kharch karu to?',
    shopping: 'Agar main shopping par {{percentage}}% kam kharch karu to?',
    cabs: 'Agar main cabs par {{percentage}}% kam kharch karu to?',
    personal_care: 'Agar main personal care par {{percentage}}% kam kharch karu to?',
    fuel: 'Agar main fuel par {{percentage}}% kam kharch karu to?',
  },
};

const localizedExplore = (
  overrides: Partial<typeof en.explore>,
  lookAheadOverrides: Partial<typeof en.lookAheadTitle> = {},
  lookBackOverrides: Partial<typeof en.lookBackTitle> = {},
): typeof en => ({
  ...en,
  explore: { ...en.explore, ...overrides },
  lookAheadTitle: { ...en.lookAheadTitle, ...lookAheadOverrides },
  lookBackTitle: { ...en.lookBackTitle, ...lookBackOverrides },
});

const translations: Record<string, typeof en> = {
  en,
  hi,
  hinglish,
  bn: localizedExplore({
    title: 'দৃশ্য অনুসন্ধান করুন',
    subtitle: 'আপনার সাম্প্রতিক আর্থিক ইতিহাস থেকে একটি পরীক্ষা বেছে নিন বা নিজেরটি লিখুন।',
    lookAhead: 'ভবিষ্যৎ পরিকল্পনা',
    past: 'ঐতিহাসিক',
    future: 'ভবিষ্যৎ',
    all: 'সব দৃশ্য',
  }),
  gu: localizedExplore({
    title: 'પરિસ્થિતિઓ અન્વેષણ કરો',
    subtitle: 'તમારા તાજેતરના આર્થિક ઇતિહાસથી એક পরীক্ষা પસંદ કરો અથવા તમારું પોતાનું લખો.',
  }),
  kn: localizedExplore({
    title: 'ಪರಿಸರಗಳನ್ನು ಅನ್ವೇಷಿಸಿ',
    subtitle: 'ನಿಮ್ಮ ಇತ್ತೀಚಿನ ಆರ್ಥಿಕ ಇತಿಹಾಸದಿಂದ ಒಂದು ಪ್ರಯೋಗವನ್ನು ಆರಿಸಿ ಅಥವಾ ನಿಮ್ಮದೇ ಆದದ್ದನ್ನು ವಿವರಿಸಿ.',
  }),
  ml: localizedExplore({
    title: 'പരിസരങ്ങൾ അന്വേഷിക്കുക',
    subtitle: 'നിങ്ങളുടെ അടുത്തകാല സാമ്പത്തിക ചരിത്രത്തെ അടിസ്ഥാനമാക്കി ഒരു പരീക്ഷ തിരഞ്ഞെടുക്കുക അല്ലെങ്കിൽ സ്വന്തമായി വിവരിക്കുക.',
  }),
  mr: localizedExplore({
    title: 'परिस्थिती शोधा',
    subtitle: 'तुमच्या अलिकडील आर्थिक इतिहासावर आधारित प्रयोग निवडा किंवा स्वतःचे वर्णन करा.',
  }),
  od: localizedExplore({
    title: 'ପରିସ୍ଥିତି ଅନୁସନ୍ଧାନ କରନ୍ତୁ',
    subtitle: 'ଆପଣଙ୍କ ନିକଟର୍ତ୍ତୀ ଆର୍ଥିକ ଇତିହାସ ଆଧାରରେ ଏକ ପରୀକ୍ଷଣ ବାଛନ୍ତୁ କିମ୍ବା ନିଜର ପରିସ୍ଥିତି ଲେଖନ୍ତୁ.',
  }),
  pa: localizedExplore({
    title: 'ਪਰੀਸਥਿਤੀਆਂ ਦੀ ਪੜਚੋਲ ਕਰੋ',
    subtitle: 'ਆਪਣੇ ਹਾਲੀਆ ਵਿੱਤੀ ਇਤਿਹਾਸ ਅਧਾਰਤ ਇੱਕ ਪ੍ਰਯੋਗ ਚੁਣੋ ਜਾਂ ਆਪਣਾ ਖੁਦ ਦਾ ਦੱਸੋ.',
  }),
  ta: localizedExplore({
    title: 'சூழ்நிலைகளை ஆராயுங்கள்',
    subtitle: 'உங்கள் சமீபத்திய நிதி வரலாற்றின் அடிப்படையில் ஒரு சோதனையைத் தேர்வு செய்யுங்கள் அல்லது சொந்தமாக விவரிக்கவும்.',
  }),
  te: localizedExplore({
    title: 'సన్నివేశాలను అన్వేషించండి',
    subtitle: 'మీ ఇటీవలి ఆర్థిక చరిత్ర ఆధారంగా ఒక పరీక్షను ఎంచుకోండి లేదా మీ స్వంతదాన్ని వివరించండి.',
  }),
};

const highlightHeadings: Record<string, string> = {
  en: 'Highlights', hi: 'मुख्य बातें', hinglish: 'Khaas baatein',
  bn: 'মূল বিষয়গুলি', gu: 'મુખ્ય મુદ્દાઓ', kn: 'ಮುಖ್ಯಾಂಶಗಳು',
  ml: 'പ്രധാന കാര്യങ്ങൾ', mr: 'ठळक मुद्दे', od: 'ମୁଖ୍ୟ ବିଷୟଗୁଡ଼ିକ',
  pa: 'ਮੁੱਖ ਗੱਲਾਂ', ta: 'முக்கிய குறிப்புகள்', te: 'ముఖ్యాంశాలు',
};

i18n.use(initReactI18next).init({
  resources: Object.fromEntries(Object.entries(translations).map(([locale, resource]) => [locale,
    { translation: { ...resource, answer: { highlights: highlightHeadings[locale] } } }])),
  lng: 'en',
  fallbackLng: 'en',
  supportedLngs: ['en', 'hi', 'hinglish', 'bn', 'gu', 'kn', 'ml', 'mr', 'od', 'pa', 'ta', 'te'],
  interpolation: { escapeValue: false },
});

export function setFrontendLocale(locale: string, scriptStyle: 'native' | 'romanized' = 'native') {
  const base = locale.split('-')[0];
  void i18n.changeLanguage(scriptStyle === 'romanized' && base === 'hi' ? 'hinglish' : base);
  document.documentElement.lang = locale;
  document.documentElement.dir = 'ltr';
}

export default i18n;
