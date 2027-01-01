import { baseApi } from "../../../services/api";

const DOCUMENT_RAG_URL = import.meta.env.VITE_DOCUMENT_RAG_URL

export const documentApi = baseApi.injectEndpoints({
    endpoints: (builder) => ({
        uploadDocument: builder.mutation<{ message: string, document_id: string }, File>({
            query: (file) => {
                const formData = new FormData()
                formData.set("file", file)
                return {
                    url: `${DOCUMENT_RAG_URL}/documents/upload`,
                    method: "POST",
                    body: formData
                }
            }
        })
    }),
})

export const { useUploadDocumentMutation } = documentApi