import { useState } from "react";

export function useSubmitNotice() {
  const [notice, setNotice] = useState("");
  const [isError, setIsError] = useState(false);

  function showNotice(text) {
    setIsError(false);
    setNotice(text);
  }

  function showError(text) {
    setIsError(true);
    setNotice(text);
  }

  function clearNotice() {
    setNotice("");
    setIsError(false);
  }

  return { notice, isError, showNotice, showError, clearNotice };
}
