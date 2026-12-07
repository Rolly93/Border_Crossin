/** @format */

import { BaseApiService } from "@/components/service/BaseApiService";
import { ILoginService } from "../type/ILoginService";
import { TLoginRequest, TLoginResponse } from "../hook/useLoginForm";

export class AuthService extends BaseApiService implements ILoginService {
  constructor() {
    super("user");
  }

  // Los errores se propagan completos: quien llama muestra el mensaje del servidor.
  async login(credentials: TLoginRequest): Promise<TLoginResponse> {
    const response = await this.api.post<TLoginResponse>(`${this.resourcePath}/login`, credentials);
    return response.data;
  }

  async logout(): Promise<void> {
    try {
      await this.api.post(`${this.resourcePath}/logout`);
    } finally {
      localStorage.removeItem("jwt_token");
    }
  }
}

export const authService = new AuthService();
