/** @format */

import i18n from "@/i18n";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { AuthenticationService } from "../service/LoginService";
import { components } from "@/types/api";
import { getErrorMessage } from "@/components/utils/errorMessage";

export type TLoginRequest = components["schemas"]["LoginRequest"];
export type TLoginResponse = components["schemas"]["LoginResponse"];

export function useLoginForm() {
  const [userData, setUserData] = useState<TLoginRequest>({
    username: "",
    password: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  const Login = async (credencials: TLoginRequest) => {
    setError("");
    setLoading(true);
    try {
      const data = await AuthenticationService.login(credencials);

      login(data.access_token);
      navigate("/");
      return data;
    } catch (err) {
      setError(getErrorMessage(err, i18n.t("login.badCredentials")));
    } finally {
      setLoading(false);
    }
  };

  return { error, loading, Login, userData, setUserData, setError };
}
