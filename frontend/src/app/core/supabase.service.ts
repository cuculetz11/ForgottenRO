import { Injectable } from '@angular/core';
import { createClient, SupabaseClient } from '@supabase/supabase-js';

import { environment } from '../../environments/environment';

/**
 * Client Supabase (Task C2): doar citire + Realtime. Login-ul e în Flask,
 * deci tokenul de la /api/auth/login se dă prin setAccessToken().
 */
@Injectable({ providedIn: 'root' })
export class SupabaseService {
  private token: string | null = null;
  private _client: SupabaseClient | null = null;

  get client(): SupabaseClient {
    if (!this._client) {
      if (!environment.supabaseUrl || !environment.supabaseAnonKey) {
        throw new Error('Lipsesc supabaseUrl sau supabaseAnonKey din src/environments/environment.ts');
      }
      this._client = createClient(environment.supabaseUrl, environment.supabaseAnonKey, {
        accessToken: async () => this.token, // null => anon
      });
    }
    return this._client;
  }

  /** La login: tokenul de la Flask; la logout: null. */
  setAccessToken(token: string | null): void {
    this.token = token;
    if (this._client) {
      void this._client.realtime.setAuth();
    }
  }
}
