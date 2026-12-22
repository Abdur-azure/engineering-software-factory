export const AI_BOILERPLATE_MARKERS = ['in conclusion', 'delve into', 'rich tapestry', 'testament to', 'game-changer'];
export function estimateTokens(text) { return Math.ceil((text || '').length / 4); }
export function calculateSavings(source, sum) { return { tokensSaved: Math.max(0, source - sum), percentage: Math.round(((source - sum) / source) * 100 || 0) }; }
export function analyzeAuthenticity(text) {
  const matches = AI_BOILERPLATE_MARKERS.filter(m => text.toLowerCase().includes(m)).length;
  if (matches >= 3) return { label: 'AI-Heavy', badgeClass: 'authenticity-low' };
  if (matches >= 1) return { label: 'Mixed', badgeClass: 'authenticity-mixed' };
  return { label: 'Human-like', badgeClass: 'authenticity-high' };
}
// ... (rest of logic for event listeners and storage)