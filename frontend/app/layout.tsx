import type { Metadata } from 'next';
import type { ReactNode } from 'react';
import '@fontsource/newsreader/400.css';
import '@fontsource/newsreader/400-italic.css';
import '@fontsource/ibm-plex-sans/400.css';
import '@fontsource/ibm-plex-sans/600.css';
import '@fontsource/ibm-plex-mono/400.css';
import './globals.css';
import './archive-components.css';
import './foundation.css';
import './financial.css';

export const metadata: Metadata = {
  title: 'Invisible Revenue | Financial Intelligence Archive',
  description: 'An evidence-led revenue assurance investigation platform. Foundation preview.',
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
