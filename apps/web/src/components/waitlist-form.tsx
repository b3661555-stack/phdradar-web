'use client';

import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { createSupabaseBrowserClient } from '@/lib/supabase/client';

type Status =
  | { kind: 'idle' }
  | { kind: 'pending' }
  | { kind: 'success' }
  | { kind: 'error'; message: string };

export function WaitlistForm() {
  const [email, setEmail] = useState('');
  const [status, setStatus] = useState<Status>({ kind: 'idle' });

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!email.trim()) return;
    setStatus({ kind: 'pending' });

    const supabase = createSupabaseBrowserClient();
    const { error } = await supabase
      .from('waitlist')
      .insert({ email: email.trim(), locale: navigator.language?.slice(0, 2) ?? 'fr' });

    if (error) {
      const isDup = /duplicate|unique/i.test(error.message);
      setStatus({
        kind: 'error',
        message: isDup ? 'Cet email est deja inscrit, merci !' : error.message,
      });
      return;
    }

    setStatus({ kind: 'success' });
    setEmail('');
  }

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-3 sm:flex-row sm:items-end">
      <div className="grid flex-1 gap-2">
        <Label htmlFor="email">Email</Label>
        <Input
          id="email"
          type="email"
          required
          placeholder="vous@example.org"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          disabled={status.kind === 'pending'}
        />
      </div>
      <Button type="submit" disabled={status.kind === 'pending'}>
        {status.kind === 'pending' ? 'Envoi...' : "S'inscrire"}
      </Button>
      {status.kind === 'success' ? (
        <p className="text-sm text-green-600 dark:text-green-400">Inscrit, a tres vite !</p>
      ) : null}
      {status.kind === 'error' ? (
        <p className="text-sm text-destructive">{status.message}</p>
      ) : null}
    </form>
  );
}
