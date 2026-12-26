export function formatINR(amount: number): string {
  const abs = Math.abs(Math.round(amount));
  const formatted = abs.toLocaleString('en-IN');
  return amount < 0 ? `−₹${formatted}` : `₹${formatted}`;
}

export function formatINRSigned(amount: number): string {
  const abs = Math.abs(Math.round(amount));
  const formatted = abs.toLocaleString('en-IN');
  if (amount > 0) return `+₹${formatted}`;
  if (amount < 0) return `−₹${formatted}`;
  return `₹0`;
}

export function formatCompactINR(amount: number): string {
  const sign = amount < 0 ? '−' : '';
  const abs = Math.abs(amount);
  if (abs >= 100000) {
    const lakhs = abs / 100000;
    return `${sign}₹${lakhs % 1 === 0 ? lakhs.toFixed(1) : lakhs.toFixed(2).replace(/0$/, '')}L`;
  }
  if (abs >= 1000) {
    return `${sign}₹${Math.round(abs / 1000)}k`;
  }
  return `${sign}₹${Math.round(abs)}`;
}
