import type { Metadata } from 'next';
import Showcase from './showcase';
import './showcase.css';

export const metadata: Metadata = {
  title: 'Design system | Invisible Revenue',
  robots: { index: false, follow: false },
};

export default function DesignSystemPage() {
  return <Showcase />;
}
