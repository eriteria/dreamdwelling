import { useEffect, useState } from "react";
import axios from "axios";

export function usePropertyTypes() {
  const [types, setTypes] = useState<{ id: number; name: string }[]>([]);

  useEffect(() => {
    axios
      .get(`${process.env.NEXT_PUBLIC_API_URL}/properties/types/`)
      .then((response) => setTypes(response.data.results))
      .catch(() => setTypes([]));
  }, []);

  return types;
}
