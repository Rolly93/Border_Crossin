import { useState, useCallback, useEffect } from "react";
<<<<<<< HEAD
=======
import { getErrorMessage } from "@/components/utils/errorMessage";
>>>>>>> feature/migrate-types-to-fastapi

interface PaginatedResponse<T> {
  data: T[];
  hasNextPage: boolean
}

export function usePaginatedList<T>(
  fetchFn: (page: number, pageSize: number) => Promise<PaginatedResponse<T> | T[]>, pageSize = 10
) {
  const [data, setData] = useState<T[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
<<<<<<< HEAD
  const [error, setError] = useState<string | string[] | null>(null);
=======
  const [error, setError] = useState<string | null>(null);
>>>>>>> feature/migrate-types-to-fastapi
  const [_page, setPage] = useState<number>(1);
  const [hasMore, setHasMore] = useState<boolean>(true);
  const fetchPage = useCallback(async (targetPage: number) => {
    try {
      setLoading(true);
      setError(null);
      const response = await fetchFn(targetPage, pageSize);


      const items: T[] = Array.isArray(response) ? response : response.data;
      const nextAvailable = Array.isArray(response) ? false : (response?.hasNextPage ?? false);


      setHasMore(nextAvailable);
      setData((prev) => (targetPage === 1 ? items : [...prev, ...items]));
      setPage(targetPage);

    } catch (err: any) {
<<<<<<< HEAD
      setError(err?.message || 'Failed to fetch data');
=======
      setError(getErrorMessage(err, "No se pudieron cargar los datos"));
>>>>>>> feature/migrate-types-to-fastapi
    } finally {
      setLoading(false);
    }
  }, [fetchFn, pageSize]);



  const fetchNextPage = useCallback(() => {
<<<<<<< HEAD
    if (!loading && hasMore) {
=======
    if (!loading && hasMore && !error) {
>>>>>>> feature/migrate-types-to-fastapi
      setPage((prevPage) => {
        fetchPage(prevPage + 1);
        return prevPage;
      });
    }
<<<<<<< HEAD
  }, [loading, hasMore, fetchPage]);
=======
  }, [loading, hasMore, error, fetchPage]);
>>>>>>> feature/migrate-types-to-fastapi

  useEffect(() => {
    fetchPage(1);
  }, [fetchPage]);

  const reset = useCallback(() => {
    setPage(1);
    setData([]);
    setHasMore(true);
  }, []);

  return {
    data,
    setData,
    loading,
    error,
    setError,
    hasMore,
    fetchPage,
    fetchNextPage,
    reset, setLoading
  };

}
