import { Platform } from 'react-native';
import Constants from 'expo-constants';
import { AssistantAction, LanguageCode } from '../../types';
import { parseVoiceIntent } from './MockApiClient';

/**
 * Apni Awaaz Production Backend API Client
 *
 * Configurable base URL:
 * - Automatically detects Metro host PC IP (e.g. 10.154.98.110:8000) when running on physical devices via Expo Go.
 * - Android Emulator: http://10.0.2.2:8000
 * - Web / iOS Simulator: http://localhost:8000
 * - Override anytime via EXPO_PUBLIC_API_BASE_URL
 */
export const getApiBaseUrl = (): string => {
  if (process.env.EXPO_PUBLIC_API_BASE_URL) {
    return process.env.EXPO_PUBLIC_API_BASE_URL;
  }

  // Automatically detect host PC IP from Expo Metro bundler
  const hostUri =
    Constants.expoConfig?.hostUri ||
    (Constants as any).manifest?.debuggerHost ||
    (Constants as any).manifest2?.extra?.expoGo?.debuggerHost;

  if (hostUri) {
    const hostIp = hostUri.split(':')[0];
    if (hostIp && hostIp !== 'localhost' && hostIp !== '127.0.0.1') {
      return `http://${hostIp}:8000`;
    }
  }

  return Platform.OS === 'android' ? 'http://10.0.2.2:8000' : 'http://localhost:8000';
};

export interface ChatApiResponse {
  conversationId: string;
  message: string;
  spokenResponse: string;
  language: string;
  detectedIntent?: string;
  action?: AssistantAction | null;
  data?: any;
}

export class BackendApiClient {
  private static timeoutMs = 6000;

  /**
   * Submits the final Wispr Flow dictated transcript or typed text to FastAPI LangGraph assistant.
   * If backend is offline or unreachable, falls back gracefully to local MockApiClient.
   */
  static async sendChatMessage(
    text: string,
    language: LanguageCode,
    conversationId?: string | null,
    userContext?: any
  ): Promise<{ spokenResponse: string; action: AssistantAction | null; isBackend: boolean }> {
    const baseUrl = getApiBaseUrl();
    const endpoint = `${baseUrl}/api/v1/chat/message`;

    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), this.timeoutMs);

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Accept: 'application/json',
        },
        body: JSON.stringify({
          conversation_id: conversationId || null,
          message: text,
          language: language,
          user_context: userContext || {},
        }),
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new Error(`HTTP error ${response.status}`);
      }

      const resJson = await response.json();
      const payload = resJson.data;

      let mappedAction: AssistantAction | null = null;
      if (payload.action) {
        mappedAction = {
          id: payload.action.action_id,
          type: payload.action.type as any,
          lifecycle: 'awaiting_confirmation',
          title: payload.action.summary,
          summary: payload.action.summary,
          spokenSummary: payload.action.spoken_summary || payload.action.summary,
          details: payload.action.payload || {},
          createdAt: new Date().toISOString(),
        };
      }

      return {
        spokenResponse: payload.spoken_response || payload.message,
        action: mappedAction,
        isBackend: true,
      };
    } catch (err: any) {
      console.warn(`[ApniAwaaz] Backend unreachable at ${endpoint} (${err?.message || err}). Active fallback to deterministic local mock engaged.`);
      const localFallback = parseVoiceIntent(text, language);
      return {
        spokenResponse: localFallback.spokenResponse,
        action: localFallback.action,
        isBackend: false,
      };
    }
  }

  /**
   * Confirms or cancels a consequential action (purchases, rides, phone calls).
   */
  static async confirmAction(
    actionId: string,
    confirmed: boolean,
    idempotencyKey?: string
  ): Promise<any> {
    const baseUrl = getApiBaseUrl();
    const endpoint = `${baseUrl}/api/v1/actions/confirm`;

    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action_id: actionId,
          confirmed: confirmed,
          idempotency_key: idempotencyKey,
        }),
      });
      const data = await response.json();
      return data.data;
    } catch (err) {
      console.warn('Could not confirm with backend:', err);
      return { status: confirmed ? 'succeeded' : 'cancelled' };
    }
  }

  /**
   * Reports Android device action execution outcome back to FastAPI.
   */
  static async reportDeviceActionResult(
    actionId: string,
    deviceActionType: string,
    success: boolean,
    resultData?: any,
    errorMessage?: string
  ): Promise<boolean> {
    const baseUrl = getApiBaseUrl();
    const endpoint = `${baseUrl}/api/v1/device-actions/result`;

    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action_id: actionId,
          device_action_type: deviceActionType,
          success: success,
          result_data: resultData,
          error_message: errorMessage,
        }),
      });
      return response.ok;
    } catch (err) {
      console.warn('Could not report device action result to backend:', err);
      return false;
    }
  }
}
