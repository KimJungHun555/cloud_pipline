const paths = {
  bowl: 'M3 10h18a9 9 0 0 1-18 0Zm4 10h10M8 3v3m4-4v4m4-3v3',
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  user: 'M20 21v-2a7 7 0 0 0-14 0v2M17 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0',
  help: 'M9.1 9a3 3 0 0 1 5.8 1c0 2-3 2-3 4m0 3h.01M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0',
  upload: 'M12 16V3m-5 5 5-5 5 5M3 15v5a1 1 0 0 0 1 1h16a1 1 0 0 0 1-1v-5',
  arrow: 'M4 12h16m-6-6 6 6-6 6',
  image: 'M3 3h18v18H3zM3 17l6-6 5 5 3-3 4 4M8 7h.01',
  check: 'm5 12 4 4L19 6',
  lock: 'M5 10h14v11H5zM8 10V6a4 4 0 0 1 8 0v4',
  menu: 'M3 6h18M3 12h18M3 18h18',
  close: 'm6 6 12 12M6 18 18 6',
  logout: 'M9 21H3V3h6m5 5 4 4-4 4M8 12h13',
}
export default function Icon({ name, size = 20 }) {
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name] || paths.image} /></svg>
}
