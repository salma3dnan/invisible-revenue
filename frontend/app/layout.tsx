import type { Metadata } from 'next';
import type { ReactNode } from 'react';
import './globals.css';

export const metadata: Metadata = {
  title: 'Invisible Revenue | Financial Intelligence Archive',
  description: 'An evidence-led revenue assurance investigation platform. Foundation preview.',
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
