export function FinancialText({ text }: { text: string }) {
  const money = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR',
    minimumFractionDigits: 0, maximumFractionDigits: 2 });
  return text.split(/((?:\u20b9|INR)\s*-?\d(?:[\d,]*\d)?(?:\.\d{1,2})?|\d+(?:\.\d+)?%)/g).map((part, i) => {
    if (i % 2 === 0) return part;
    if (part.endsWith('%')) return <strong key={i}>{part}</strong>;
    const value = Number(part.replace(/\u20b9|INR|,|\s/g, ''));
    return <strong key={i}>{Number.isFinite(value) ? money.format(value) : part}</strong>;
  });
}
