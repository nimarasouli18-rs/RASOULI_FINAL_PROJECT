--
-- PostgreSQL database dump
--

\restrict dm8rrgirfrDELjfmlGYgq8XwZLXUbgq1rAdFWC4STm5vViJZgRIB3p9df8jXClc

-- Dumped from database version 16.16 (Debian 16.16-1.pgdg13+1)
-- Dumped by pg_dump version 16.16 (Debian 16.16-1.pgdg13+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: products; Type: TABLE; Schema: public; Owner: storeflow
--

CREATE TABLE public.products (
    id integer NOT NULL,
    name character varying(100) NOT NULL,
    price double precision NOT NULL,
    stock integer NOT NULL,
    category character varying(100)
);


ALTER TABLE public.products OWNER TO storeflow;

--
-- Name: products_id_seq; Type: SEQUENCE; Schema: public; Owner: storeflow
--

CREATE SEQUENCE public.products_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.products_id_seq OWNER TO storeflow;

--
-- Name: products_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: storeflow
--

ALTER SEQUENCE public.products_id_seq OWNED BY public.products.id;


--
-- Name: products id; Type: DEFAULT; Schema: public; Owner: storeflow
--

ALTER TABLE ONLY public.products ALTER COLUMN id SET DEFAULT nextval('public.products_id_seq'::regclass);


--
-- Data for Name: products; Type: TABLE DATA; Schema: public; Owner: storeflow
--

COPY public.products (id, name, price, stock, category) FROM stdin;
2	لبتاب ASUS	200000000	1	LAPTOP
3	لبتاب LENOVO	250000000	10	LAPTOP
\.


--
-- Name: products_id_seq; Type: SEQUENCE SET; Schema: public; Owner: storeflow
--

SELECT pg_catalog.setval('public.products_id_seq', 4, true);


--
-- Name: products products_name_key; Type: CONSTRAINT; Schema: public; Owner: storeflow
--

ALTER TABLE ONLY public.products
    ADD CONSTRAINT products_name_key UNIQUE (name);


--
-- Name: products products_pkey; Type: CONSTRAINT; Schema: public; Owner: storeflow
--

ALTER TABLE ONLY public.products
    ADD CONSTRAINT products_pkey PRIMARY KEY (id);


--
-- Name: ix_products_id; Type: INDEX; Schema: public; Owner: storeflow
--

CREATE INDEX ix_products_id ON public.products USING btree (id);


--
-- PostgreSQL database dump complete
--

\unrestrict dm8rrgirfrDELjfmlGYgq8XwZLXUbgq1rAdFWC4STm5vViJZgRIB3p9df8jXClc

