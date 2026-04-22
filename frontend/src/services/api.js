const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

export const analyzeTicker = async (ticker, forceRefresh = false) => {
  const url = new URL(`${API_BASE_URL}/analyze`);
  if (forceRefresh) url.searchParams.append('force_refresh', 'true');

  const response = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ticker: ticker.toUpperCase() }),
  });

  if (!response.ok) {
    const errData = await response.json().catch(() => ({}));
    throw new Error(errData.summary || `Pipeline Error: ${response.status}`);
  }

  return response.json();
};