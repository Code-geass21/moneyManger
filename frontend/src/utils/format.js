/** Display-only formatting utilities. All monetary calculations happen on the server. */

export function formatTimestamp(isoString) {
  if (!isoString) return "";
  return new Date(isoString).toLocaleString();
}
