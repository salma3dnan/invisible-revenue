'use client';

import { Button, State } from '../components/archive';

export default function RouteError({ reset }: { reset: () => void }) {
  return <main className="ir-access"><h1>Page unavailable</h1>
    <State kind="error">The request could not be completed. Try again in a moment.</State>
    <Button onClick={reset}>Try again</Button> <a href="/">Back to the landing page</a>
  </main>;
}
