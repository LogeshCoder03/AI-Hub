import { createApi, fetchBaseQuery } from "@reduxjs/toolkit/query/react";

const baseQuery = fetchBaseQuery({
    baseUrl: "",
})

export const baseApi = createApi({
    reducerPath: "api",

    baseQuery: baseQuery,

    tagTypes: ["Auth", "Projects", "User","Rag"],

    endpoints: () => ({}),
});
