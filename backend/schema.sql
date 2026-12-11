--
-- PostgreSQL database dump
--



SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: reject_audit_logs_mutation(); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.reject_audit_logs_mutation() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
    RAISE EXCEPTION 'audit_logs is append-only';
END;
$$;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: academic_term; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.academic_term (
    academic_year integer NOT NULL,
    term character varying(10) NOT NULL,
    term_code character varying(6) NOT NULL,
    description character varying(30) NOT NULL,
    starts_on date NOT NULL,
    ends_on date NOT NULL,
    synced_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_academic_term_dates CHECK ((ends_on >= starts_on)),
    CONSTRAINT chk_academic_term_term CHECK (((term)::text = ANY ((ARRAY['fall'::character varying, 'spring'::character varying])::text[])))
);


--
-- Name: audit_logs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.audit_logs (
    id integer NOT NULL,
    staff_id integer,
    faculty_id integer,
    role_id integer,
    person_name character varying(128) NOT NULL,
    action character varying(16) NOT NULL,
    table_name character varying(32) NOT NULL,
    row_id integer,
    summary text NOT NULL,
    details jsonb,
    is_unusual boolean DEFAULT false NOT NULL,
    unusual_reasons text[] DEFAULT '{}'::text[] NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_audit_logs_action CHECK (((action)::text = ANY ((ARRAY['view'::character varying, 'add'::character varying, 'edit'::character varying, 'remove'::character varying, 'sync'::character varying])::text[]))),
    CONSTRAINT chk_audit_logs_staff CHECK (((staff_id IS NULL) OR (faculty_id IS NULL)))
);


--
-- Name: audit_logs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.audit_logs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: audit_logs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.audit_logs_id_seq OWNED BY public.audit_logs.id;


--
-- Name: auth_session; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.auth_session (
    id_hash character(64) NOT NULL,
    subject text,
    access_token text NOT NULL,
    refresh_token text DEFAULT ''::text NOT NULL,
    id_token text DEFAULT ''::text NOT NULL,
    access_expires_at timestamp with time zone NOT NULL,
    expires_at timestamp with time zone NOT NULL,
    active_role character varying(64),
    active_faculty_id integer,
    active_staff_id integer,
    active_review_id integer,
    active_dossier_id integer,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: banner_conflict; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.banner_conflict (
    id integer NOT NULL,
    kind character varying(20) NOT NULL,
    banner_id character varying(30) NOT NULL,
    faculty_id integer,
    field character varying(32) DEFAULT ''::character varying NOT NULL,
    our_value text,
    banner_value text,
    banner_row jsonb,
    status character varying(10) DEFAULT 'open'::character varying NOT NULL,
    resolution character varying(20),
    detected_at timestamp with time zone DEFAULT now() NOT NULL,
    resolved_at timestamp with time zone,
    resolved_by_staff_id integer,
    CONSTRAINT chk_banner_conflict_kind CHECK (((kind)::text = ANY ((ARRAY['field'::character varying, 'office'::character varying, 'new_person'::character varying, 'email_collision'::character varying, 'departed'::character varying, 'returned'::character varying])::text[]))),
    CONSTRAINT chk_banner_conflict_resolution CHECK (((resolution IS NULL) OR ((resolution)::text = ANY ((ARRAY['use_banner'::character varying, 'keep_ours'::character varying, 'add'::character varying, 'same_person'::character varying, 'ignored'::character varying, 'cleared'::character varying, 'edited'::character varying, 'reverted'::character varying, 'mark_left'::character varying, 'mark_returned'::character varying])::text[])))),
    CONSTRAINT chk_banner_conflict_status CHECK (((status)::text = ANY ((ARRAY['open'::character varying, 'resolved'::character varying])::text[])))
);


--
-- Name: banner_conflict_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.banner_conflict_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: banner_conflict_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.banner_conflict_id_seq OWNED BY public.banner_conflict.id;


--
-- Name: banner_course; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.banner_course (
    banner_id character varying(30) NOT NULL,
    term_code text NOT NULL,
    crn text NOT NULL,
    term_description text,
    start_date date,
    subject_code text,
    course_number text,
    section_number text,
    course_title text,
    schedule_type text,
    section_status text,
    enrollment integer,
    max_enrollment integer,
    is_primary_instructor boolean DEFAULT false NOT NULL,
    synced_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: banner_sync_run; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.banner_sync_run (
    id integer NOT NULL,
    trigger text NOT NULL,
    status text NOT NULL,
    started_at timestamp with time zone DEFAULT now() NOT NULL,
    finished_at timestamp with time zone,
    faculty_pulled integer,
    courses_pulled integer,
    message text,
    CONSTRAINT banner_sync_run_status_check CHECK ((status = ANY (ARRAY['running'::text, 'succeeded'::text, 'failed'::text]))),
    CONSTRAINT banner_sync_run_trigger_check CHECK ((trigger = ANY (ARRAY['manual'::text, 'scheduled'::text])))
);


--
-- Name: banner_sync_run_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.banner_sync_run_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: banner_sync_run_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.banner_sync_run_id_seq OWNED BY public.banner_sync_run.id;


--
-- Name: comprehensive_review; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.comprehensive_review (
    id integer NOT NULL,
    review_id integer NOT NULL,
    kind character varying(12) DEFAULT 'group'::character varying NOT NULL,
    owner_faculty_id integer,
    source character varying(8) NOT NULL,
    status character varying(12) NOT NULL,
    payload jsonb,
    doc_id integer,
    submitted_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by_faculty_id integer NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_by_faculty_id integer NOT NULL,
    pdf_path character varying(512),
    pdf_hash character varying(64),
    CONSTRAINT chk_comprehensive_review_kind CHECK (((kind)::text = ANY ((ARRAY['group'::character varying, 'additional'::character varying])::text[]))),
    CONSTRAINT chk_comprehensive_review_owner CHECK (((((kind)::text = 'group'::text) AND (owner_faculty_id IS NULL)) OR (((kind)::text = 'additional'::text) AND (owner_faculty_id IS NOT NULL)))),
    CONSTRAINT chk_comprehensive_review_source CHECK (((source)::text = ANY ((ARRAY['form'::character varying, 'file'::character varying])::text[]))),
    CONSTRAINT chk_comprehensive_review_status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'submitted'::character varying])::text[]))),
    CONSTRAINT chk_comprehensive_review_xor CHECK (((((source)::text = 'form'::text) AND (payload IS NOT NULL) AND (doc_id IS NULL)) OR (((source)::text = 'file'::text) AND (doc_id IS NOT NULL) AND (payload IS NULL))))
);


--
-- Name: comprehensive_review_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.comprehensive_review_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: comprehensive_review_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.comprehensive_review_id_seq OWNED BY public.comprehensive_review.id;


--
-- Name: course_observation; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.course_observation (
    id integer NOT NULL,
    content text,
    fac_review_id integer NOT NULL,
    source character varying(8) NOT NULL,
    status character varying(12) NOT NULL,
    payload jsonb,
    doc_id integer,
    form_type character varying(8) DEFAULT 'c1'::character varying NOT NULL,
    course_observed character varying(64),
    observed_on date,
    submitted_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by_faculty_id integer NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_by_faculty_id integer NOT NULL,
    pdf_path character varying(512),
    pdf_hash character varying(64),
    CONSTRAINT chk_course_observation_form_type CHECK (((form_type)::text = ANY ((ARRAY['c1'::character varying, 'c2'::character varying, 'c3'::character varying])::text[]))),
    CONSTRAINT chk_course_observation_source CHECK (((source)::text = ANY ((ARRAY['form'::character varying, 'file'::character varying])::text[]))),
    CONSTRAINT chk_course_observation_status CHECK (((status)::text = ANY ((ARRAY['draft'::character varying, 'submitted'::character varying])::text[]))),
    CONSTRAINT chk_course_observation_xor CHECK (((((source)::text = 'form'::text) AND (payload IS NOT NULL) AND (doc_id IS NULL)) OR (((source)::text = 'file'::text) AND (doc_id IS NOT NULL) AND (payload IS NULL))))
);


--
-- Name: course_observation_evidence; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.course_observation_evidence (
    id integer NOT NULL,
    course_observation_id integer NOT NULL,
    criterion_index integer NOT NULL,
    doc_id integer NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by_faculty_id integer NOT NULL,
    CONSTRAINT course_observation_evidence_criterion_index_check CHECK ((criterion_index >= 0))
);


--
-- Name: course_observation_evidence_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.course_observation_evidence_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: course_observation_evidence_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.course_observation_evidence_id_seq OWNED BY public.course_observation_evidence.id;


--
-- Name: course_observation_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.course_observation_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: course_observation_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.course_observation_id_seq OWNED BY public.course_observation.id;


--
-- Name: department_division; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.department_division (
    department_code character varying(10) NOT NULL,
    division character varying(148) NOT NULL
);


--
-- Name: doc; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.doc (
    id integer NOT NULL,
    doctype_id integer NOT NULL,
    category_id integer NOT NULL,
    faculty_id integer NOT NULL,
    name character varying(64) NOT NULL,
    file_path character varying(512) NOT NULL,
    is_submitted boolean DEFAULT false NOT NULL,
    is_locked boolean DEFAULT false NOT NULL,
    is_sample boolean DEFAULT false NOT NULL,
    file_modified_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by_faculty_id integer NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_by_faculty_id integer NOT NULL,
    folder_id integer,
    is_from_academic_affairs boolean DEFAULT false NOT NULL
);


--
-- Name: doc_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.doc_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: doc_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.doc_id_seq OWNED BY public.doc.id;


--
-- Name: doc_review; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.doc_review (
    id integer NOT NULL,
    doc_id integer,
    review_id integer NOT NULL,
    response_id integer,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by_faculty_id integer NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_by_faculty_id integer NOT NULL,
    CONSTRAINT chk_doc_review_link CHECK (((doc_id IS NOT NULL) OR (response_id IS NOT NULL)))
);


--
-- Name: doc_review_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.doc_review_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: doc_review_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.doc_review_id_seq OWNED BY public.doc_review.id;


--
-- Name: doc_type; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.doc_type (
    id integer NOT NULL,
    type character varying(16) NOT NULL,
    mime character varying(128) NOT NULL
);


--
-- Name: doc_type_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.doc_type_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: doc_type_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.doc_type_id_seq OWNED BY public.doc_type.id;


--
-- Name: dossier; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.dossier (
    id integer NOT NULL,
    faculty_id integer NOT NULL,
    created_date date NOT NULL,
    submitted_at timestamp with time zone,
    training_completed boolean DEFAULT false NOT NULL,
    needs_cycle_choice boolean DEFAULT false NOT NULL,
    aa_status character varying(12),
    aa_decided_at timestamp with time zone,
    aa_decided_by_staff_id integer,
    aa_return_note text,
    due_extended_to date,
    CONSTRAINT chk_dossier_aa_status CHECK (((aa_status)::text = ANY ((ARRAY['pending'::character varying, 'approved'::character varying, 'returned'::character varying])::text[])))
);


--
-- Name: dossier_category; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.dossier_category (
    id integer NOT NULL,
    label character varying(128) NOT NULL,
    sort_order integer NOT NULL
);


--
-- Name: dossier_category_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.dossier_category_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: dossier_category_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.dossier_category_id_seq OWNED BY public.dossier_category.id;


--
-- Name: dossier_doc; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.dossier_doc (
    id integer NOT NULL,
    dossier_id integer NOT NULL,
    doc_id integer NOT NULL
);


--
-- Name: dossier_doc_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.dossier_doc_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: dossier_doc_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.dossier_doc_id_seq OWNED BY public.dossier_doc.id;


--
-- Name: dossier_folder; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.dossier_folder (
    id integer NOT NULL,
    dossier_id integer NOT NULL,
    category_id integer NOT NULL,
    parent_id integer,
    name character varying(64) NOT NULL
);


--
-- Name: dossier_folder_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.dossier_folder_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: dossier_folder_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.dossier_folder_id_seq OWNED BY public.dossier_folder.id;


--
-- Name: dossier_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.dossier_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: dossier_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.dossier_id_seq OWNED BY public.dossier.id;


--
-- Name: dossier_return_note; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.dossier_return_note (
    id integer NOT NULL,
    dossier_id integer NOT NULL,
    note text NOT NULL,
    staff_id integer,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: dossier_return_note_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.dossier_return_note_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: dossier_return_note_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.dossier_return_note_id_seq OWNED BY public.dossier_return_note.id;


--
-- Name: email_message; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.email_message (
    id integer NOT NULL,
    dedupe_key text NOT NULL,
    email_code text NOT NULL,
    kind text NOT NULL,
    delivery text NOT NULL,
    recipient_email text NOT NULL,
    recipient_name text,
    review_id integer,
    subject text NOT NULL,
    content jsonb NOT NULL,
    status text DEFAULT 'pending'::text NOT NULL,
    attempts integer DEFAULT 0 NOT NULL,
    last_error text,
    summary_id integer,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    sent_at timestamp with time zone,
    CONSTRAINT email_message_delivery_check CHECK ((delivery = ANY (ARRAY['immediate'::text, 'summary'::text]))),
    CONSTRAINT email_message_kind_check CHECK ((kind = ANY (ARRAY['notification'::text, 'reminder'::text]))),
    CONSTRAINT email_message_recipient_email_check CHECK ((recipient_email = lower(recipient_email))),
    CONSTRAINT email_message_status_check CHECK ((status = ANY (ARRAY['pending'::text, 'sent'::text, 'skipped'::text, 'failed'::text])))
);


--
-- Name: email_message_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.email_message_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: email_message_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.email_message_id_seq OWNED BY public.email_message.id;


--
-- Name: email_preference; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.email_preference (
    email text NOT NULL,
    delivery text NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT email_preference_delivery_check CHECK ((delivery = ANY (ARRAY['immediate'::text, 'summary'::text]))),
    CONSTRAINT email_preference_email_check CHECK ((email = lower(email)))
);


--
-- Name: email_setting; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.email_setting (
    key text NOT NULL,
    value text NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_by_staff_id integer
);


--
-- Name: email_summary; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.email_summary (
    id integer NOT NULL,
    recipient_email text NOT NULL,
    summary_date date NOT NULL,
    status text DEFAULT 'pending'::text NOT NULL,
    attempts integer DEFAULT 0 NOT NULL,
    last_error text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    sent_at timestamp with time zone,
    CONSTRAINT email_summary_recipient_email_check CHECK ((recipient_email = lower(recipient_email))),
    CONSTRAINT email_summary_status_check CHECK ((status = ANY (ARRAY['pending'::text, 'sent'::text, 'skipped'::text, 'failed'::text])))
);


--
-- Name: email_summary_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.email_summary_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: email_summary_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.email_summary_id_seq OWNED BY public.email_summary.id;


--
-- Name: email_summary_run; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.email_summary_run (
    run_date date NOT NULL,
    started_at timestamp with time zone DEFAULT now() NOT NULL,
    finished_at timestamp with time zone
);


--
-- Name: fac_review; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.fac_review (
    id integer NOT NULL,
    fac_id integer NOT NULL,
    role_id integer NOT NULL,
    review_id integer NOT NULL,
    lor_approval_status boolean,
    lor_approval_decided_at timestamp with time zone,
    form_d_ack_status boolean,
    form_d_ack_at timestamp with time zone,
    dossier_reviewed_at timestamp with time zone,
    comprehensive_prepared_at timestamp with time zone,
    access_ends_at timestamp with time zone,
    removed_at timestamp with time zone
);


--
-- Name: fac_review_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.fac_review_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: fac_review_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.fac_review_id_seq OWNED BY public.fac_review.id;


--
-- Name: faculty; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.faculty (
    id integer NOT NULL,
    banner_id character varying(30) NOT NULL,
    first_name character varying(60) NOT NULL,
    last_name character varying(60) NOT NULL,
    email character varying(148) NOT NULL,
    department character varying(148),
    division character varying(148),
    tenure_status character varying(20),
    role_id integer NOT NULL,
    rank character varying(30),
    first_hire_date date,
    rank_started_on date,
    tenure_awarded_on date,
    has_terminal_degree boolean DEFAULT false NOT NULL,
    advancement_opt_in boolean,
    advancement_opt_in_changed_at timestamp with time zone,
    banner_synced_at timestamp with time zone,
    badger_id character varying(16),
    employee_class character varying(60),
    banner_job_title character varying(148),
    storage_folder character varying(160),
    left_on date
);


--
-- Name: faculty_field_sync; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.faculty_field_sync (
    faculty_id integer NOT NULL,
    field character varying(32) NOT NULL,
    is_custom boolean DEFAULT false NOT NULL,
    last_banner_value text,
    acknowledged_banner_value text,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_by_staff_id integer
);


--
-- Name: faculty_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.faculty_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: faculty_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.faculty_id_seq OWNED BY public.faculty.id;


--
-- Name: faculty_office; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.faculty_office (
    id integer NOT NULL,
    faculty_id integer NOT NULL,
    office character varying(32) NOT NULL,
    department character varying(148),
    division character varying(148),
    started_on date NOT NULL,
    ended_on date,
    CONSTRAINT chk_faculty_office_kind CHECK (((office)::text = ANY ((ARRAY['department_chair'::character varying, 'division_dean'::character varying])::text[])))
);


--
-- Name: faculty_office_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.faculty_office_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: faculty_office_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.faculty_office_id_seq OWNED BY public.faculty_office.id;


--
-- Name: faculty_record_field; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.faculty_record_field (
    faculty_id integer NOT NULL,
    field_key character varying(48) NOT NULL,
    value text NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_by_staff_id integer
);


--
-- Name: response; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.response (
    id integer NOT NULL,
    content bytea NOT NULL,
    is_submitted boolean DEFAULT false NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by_faculty_id integer NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_by_faculty_id integer NOT NULL,
    superseded_at timestamp with time zone
);


--
-- Name: response_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.response_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: response_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.response_id_seq OWNED BY public.response.id;


--
-- Name: review; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.review (
    id integer NOT NULL,
    type_id integer NOT NULL,
    dossier_id integer,
    pres_approve boolean,
    pres_changed_at timestamp with time zone,
    provost_forward boolean,
    provost_changed_at timestamp with time zone,
    bot_approve boolean,
    bot_changed_at timestamp with time zone,
    at_forward boolean,
    at_changed_at timestamp with time zone,
    fet_forward boolean,
    fet_forward_changed_at timestamp with time zone,
    date_started date NOT NULL,
    date_due date NOT NULL,
    target_rank character varying(30),
    lor_sent_at timestamp with time zone,
    lor_sent_candidate boolean DEFAULT false NOT NULL,
    lor_sent_chair boolean DEFAULT false NOT NULL,
    lor_sent_dean boolean DEFAULT false NOT NULL,
    letter_due_extended_to date,
    response_due_extended_to date,
    packet_due_extended_to date,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    created_by_faculty_id integer,
    created_by_staff_id integer,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_by_staff_id integer,
    updated_by_faculty_id integer,
    at_recommend boolean,
    at_recommend_changed_at timestamp with time zone,
    at_synopsis text,
    lor_revised_at timestamp with time zone,
    at_synopsis_submitted_at timestamp with time zone,
    at_synopsis_pdf_path character varying(512),
    at_synopsis_pdf_hash character varying(64),
    dossier_copied_at timestamp with time zone,
    ended_early_at timestamp with time zone,
    ended_early_by_staff_id integer,
    ended_early_reason text,
    CONSTRAINT chk_review_accessor CHECK (((updated_by_staff_id IS NOT NULL) OR (updated_by_faculty_id IS NOT NULL))),
    CONSTRAINT chk_review_created_by CHECK (((created_by_faculty_id IS NOT NULL) OR (created_by_staff_id IS NOT NULL)))
);


--
-- Name: review_folder_grant; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.review_folder_grant (
    review_id integer NOT NULL,
    group_name text NOT NULL,
    group_id integer,
    folder_path text,
    status text DEFAULT 'pending'::text NOT NULL,
    share_attempts integer DEFAULT 0 NOT NULL,
    last_error text,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    sync_claimed_until timestamp with time zone,
    should_resync boolean DEFAULT false,
    CONSTRAINT review_folder_grant_status_check CHECK ((status = ANY (ARRAY['pending'::text, 'active'::text, 'revoking'::text, 'revoked'::text, 'failed'::text])))
);


--
-- Name: review_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.review_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: review_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.review_id_seq OWNED BY public.review.id;


--
-- Name: review_type; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.review_type (
    id integer NOT NULL,
    type character varying(32) NOT NULL
);


--
-- Name: review_type_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.review_type_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: review_type_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.review_type_id_seq OWNED BY public.review_type.id;


--
-- Name: role; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.role (
    id integer NOT NULL,
    name character varying(20) NOT NULL,
    is_staff boolean NOT NULL
);


--
-- Name: role_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.role_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: role_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.role_id_seq OWNED BY public.role.id;


--
-- Name: schema_migrations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.schema_migrations (
    version character varying NOT NULL
);


--
-- Name: sharepoint_access_test; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.sharepoint_access_test (
    id uuid NOT NULL,
    created_by text NOT NULL,
    reviewers jsonb NOT NULL,
    group_name text NOT NULL,
    group_id integer,
    folder_path text,
    status text DEFAULT 'provisioning'::text NOT NULL,
    expires_at timestamp with time zone NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    last_error text,
    CONSTRAINT sharepoint_access_test_status_check CHECK ((status = ANY (ARRAY['provisioning'::text, 'active'::text, 'revoking'::text, 'revoked'::text, 'deleting'::text, 'deleted'::text, 'failed'::text])))
);


--
-- Name: staff; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.staff (
    id integer NOT NULL,
    first_name character varying(64) NOT NULL,
    last_name character varying(64) NOT NULL,
    email character varying(128) NOT NULL,
    role_id integer NOT NULL
);


--
-- Name: staff_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.staff_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: staff_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.staff_id_seq OWNED BY public.staff.id;


--
-- Name: staff_review; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.staff_review (
    id integer NOT NULL,
    staff_id integer NOT NULL,
    role_id integer NOT NULL,
    review_id integer NOT NULL
);


--
-- Name: staff_review_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.staff_review_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: staff_review_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.staff_review_id_seq OWNED BY public.staff_review.id;


--
-- Name: staff_role; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.staff_role (
    id integer NOT NULL,
    staff_id integer NOT NULL,
    role_id integer NOT NULL,
    granted_at timestamp with time zone DEFAULT now(),
    granted_by_staff_id integer,
    revoked_at timestamp with time zone,
    revoked_by_staff_id integer,
    CONSTRAINT chk_staff_role_revoked_by CHECK (((revoked_by_staff_id IS NULL) OR (revoked_at IS NOT NULL)))
);


--
-- Name: staff_role_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.staff_role_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: staff_role_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.staff_role_id_seq OWNED BY public.staff_role.id;


--
-- Name: audit_logs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_logs ALTER COLUMN id SET DEFAULT nextval('public.audit_logs_id_seq'::regclass);


--
-- Name: banner_conflict id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.banner_conflict ALTER COLUMN id SET DEFAULT nextval('public.banner_conflict_id_seq'::regclass);


--
-- Name: banner_sync_run id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.banner_sync_run ALTER COLUMN id SET DEFAULT nextval('public.banner_sync_run_id_seq'::regclass);


--
-- Name: comprehensive_review id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprehensive_review ALTER COLUMN id SET DEFAULT nextval('public.comprehensive_review_id_seq'::regclass);


--
-- Name: course_observation id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.course_observation ALTER COLUMN id SET DEFAULT nextval('public.course_observation_id_seq'::regclass);


--
-- Name: course_observation_evidence id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.course_observation_evidence ALTER COLUMN id SET DEFAULT nextval('public.course_observation_evidence_id_seq'::regclass);


--
-- Name: doc id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc ALTER COLUMN id SET DEFAULT nextval('public.doc_id_seq'::regclass);


--
-- Name: doc_review id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc_review ALTER COLUMN id SET DEFAULT nextval('public.doc_review_id_seq'::regclass);


--
-- Name: doc_type id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc_type ALTER COLUMN id SET DEFAULT nextval('public.doc_type_id_seq'::regclass);


--
-- Name: dossier id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier ALTER COLUMN id SET DEFAULT nextval('public.dossier_id_seq'::regclass);


--
-- Name: dossier_category id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_category ALTER COLUMN id SET DEFAULT nextval('public.dossier_category_id_seq'::regclass);


--
-- Name: dossier_doc id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_doc ALTER COLUMN id SET DEFAULT nextval('public.dossier_doc_id_seq'::regclass);


--
-- Name: dossier_folder id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_folder ALTER COLUMN id SET DEFAULT nextval('public.dossier_folder_id_seq'::regclass);


--
-- Name: dossier_return_note id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_return_note ALTER COLUMN id SET DEFAULT nextval('public.dossier_return_note_id_seq'::regclass);


--
-- Name: email_message id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_message ALTER COLUMN id SET DEFAULT nextval('public.email_message_id_seq'::regclass);


--
-- Name: email_summary id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_summary ALTER COLUMN id SET DEFAULT nextval('public.email_summary_id_seq'::regclass);


--
-- Name: fac_review id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fac_review ALTER COLUMN id SET DEFAULT nextval('public.fac_review_id_seq'::regclass);


--
-- Name: faculty id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty ALTER COLUMN id SET DEFAULT nextval('public.faculty_id_seq'::regclass);


--
-- Name: faculty_office id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty_office ALTER COLUMN id SET DEFAULT nextval('public.faculty_office_id_seq'::regclass);


--
-- Name: response id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.response ALTER COLUMN id SET DEFAULT nextval('public.response_id_seq'::regclass);


--
-- Name: review id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review ALTER COLUMN id SET DEFAULT nextval('public.review_id_seq'::regclass);


--
-- Name: review_type id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review_type ALTER COLUMN id SET DEFAULT nextval('public.review_type_id_seq'::regclass);


--
-- Name: role id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role ALTER COLUMN id SET DEFAULT nextval('public.role_id_seq'::regclass);


--
-- Name: staff id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff ALTER COLUMN id SET DEFAULT nextval('public.staff_id_seq'::regclass);


--
-- Name: staff_review id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff_review ALTER COLUMN id SET DEFAULT nextval('public.staff_review_id_seq'::regclass);


--
-- Name: staff_role id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff_role ALTER COLUMN id SET DEFAULT nextval('public.staff_role_id_seq'::regclass);


--
-- Name: academic_term academic_term_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.academic_term
    ADD CONSTRAINT academic_term_pkey PRIMARY KEY (academic_year, term);


--
-- Name: audit_logs audit_logs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_logs
    ADD CONSTRAINT audit_logs_pkey PRIMARY KEY (id);


--
-- Name: auth_session auth_session_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_session
    ADD CONSTRAINT auth_session_pkey PRIMARY KEY (id_hash);


--
-- Name: banner_conflict banner_conflict_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.banner_conflict
    ADD CONSTRAINT banner_conflict_pkey PRIMARY KEY (id);


--
-- Name: banner_course banner_course_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.banner_course
    ADD CONSTRAINT banner_course_pkey PRIMARY KEY (banner_id, term_code, crn);


--
-- Name: banner_sync_run banner_sync_run_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.banner_sync_run
    ADD CONSTRAINT banner_sync_run_pkey PRIMARY KEY (id);


--
-- Name: comprehensive_review comprehensive_review_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprehensive_review
    ADD CONSTRAINT comprehensive_review_pkey PRIMARY KEY (id);


--
-- Name: course_observation_evidence course_observation_evidence_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.course_observation_evidence
    ADD CONSTRAINT course_observation_evidence_pkey PRIMARY KEY (id);


--
-- Name: course_observation course_observation_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.course_observation
    ADD CONSTRAINT course_observation_pkey PRIMARY KEY (id);


--
-- Name: department_division department_division_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.department_division
    ADD CONSTRAINT department_division_pkey PRIMARY KEY (department_code);


--
-- Name: doc doc_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc
    ADD CONSTRAINT doc_pkey PRIMARY KEY (id);


--
-- Name: doc_review doc_review_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc_review
    ADD CONSTRAINT doc_review_pkey PRIMARY KEY (id);


--
-- Name: doc_type doc_type_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc_type
    ADD CONSTRAINT doc_type_pkey PRIMARY KEY (id);


--
-- Name: doc_type doc_type_type_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc_type
    ADD CONSTRAINT doc_type_type_key UNIQUE (type);


--
-- Name: dossier_category dossier_category_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_category
    ADD CONSTRAINT dossier_category_pkey PRIMARY KEY (id);


--
-- Name: dossier_doc dossier_doc_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_doc
    ADD CONSTRAINT dossier_doc_pkey PRIMARY KEY (id);


--
-- Name: dossier_folder dossier_folder_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_folder
    ADD CONSTRAINT dossier_folder_pkey PRIMARY KEY (id);


--
-- Name: dossier dossier_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier
    ADD CONSTRAINT dossier_pkey PRIMARY KEY (id);


--
-- Name: dossier_return_note dossier_return_note_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_return_note
    ADD CONSTRAINT dossier_return_note_pkey PRIMARY KEY (id);


--
-- Name: email_message email_message_dedupe_key_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_message
    ADD CONSTRAINT email_message_dedupe_key_key UNIQUE (dedupe_key);


--
-- Name: email_message email_message_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_message
    ADD CONSTRAINT email_message_pkey PRIMARY KEY (id);


--
-- Name: email_preference email_preference_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_preference
    ADD CONSTRAINT email_preference_pkey PRIMARY KEY (email);


--
-- Name: email_setting email_setting_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_setting
    ADD CONSTRAINT email_setting_pkey PRIMARY KEY (key);


--
-- Name: email_summary email_summary_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_summary
    ADD CONSTRAINT email_summary_pkey PRIMARY KEY (id);


--
-- Name: email_summary email_summary_recipient_email_summary_date_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_summary
    ADD CONSTRAINT email_summary_recipient_email_summary_date_key UNIQUE (recipient_email, summary_date);


--
-- Name: email_summary_run email_summary_run_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_summary_run
    ADD CONSTRAINT email_summary_run_pkey PRIMARY KEY (run_date);


--
-- Name: fac_review fac_review_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fac_review
    ADD CONSTRAINT fac_review_pkey PRIMARY KEY (id);


--
-- Name: faculty faculty_badger_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty
    ADD CONSTRAINT faculty_badger_id_key UNIQUE (badger_id);


--
-- Name: faculty faculty_banner_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty
    ADD CONSTRAINT faculty_banner_id_key UNIQUE (banner_id);


--
-- Name: faculty_field_sync faculty_field_sync_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty_field_sync
    ADD CONSTRAINT faculty_field_sync_pkey PRIMARY KEY (faculty_id, field);


--
-- Name: faculty_office faculty_office_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty_office
    ADD CONSTRAINT faculty_office_pkey PRIMARY KEY (id);


--
-- Name: faculty faculty_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty
    ADD CONSTRAINT faculty_pkey PRIMARY KEY (id);


--
-- Name: faculty_record_field faculty_record_field_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty_record_field
    ADD CONSTRAINT faculty_record_field_pkey PRIMARY KEY (faculty_id, field_key);


--
-- Name: response response_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.response
    ADD CONSTRAINT response_pkey PRIMARY KEY (id);


--
-- Name: review_folder_grant review_folder_grant_group_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review_folder_grant
    ADD CONSTRAINT review_folder_grant_group_name_key UNIQUE (group_name);


--
-- Name: review_folder_grant review_folder_grant_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review_folder_grant
    ADD CONSTRAINT review_folder_grant_pkey PRIMARY KEY (review_id);


--
-- Name: review review_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review
    ADD CONSTRAINT review_pkey PRIMARY KEY (id);


--
-- Name: review_type review_type_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review_type
    ADD CONSTRAINT review_type_pkey PRIMARY KEY (id);


--
-- Name: review_type review_type_type_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review_type
    ADD CONSTRAINT review_type_type_key UNIQUE (type);


--
-- Name: role role_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role
    ADD CONSTRAINT role_name_key UNIQUE (name);


--
-- Name: role role_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.role
    ADD CONSTRAINT role_pkey PRIMARY KEY (id);


--
-- Name: schema_migrations schema_migrations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.schema_migrations
    ADD CONSTRAINT schema_migrations_pkey PRIMARY KEY (version);


--
-- Name: sharepoint_access_test sharepoint_access_test_group_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sharepoint_access_test
    ADD CONSTRAINT sharepoint_access_test_group_name_key UNIQUE (group_name);


--
-- Name: sharepoint_access_test sharepoint_access_test_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sharepoint_access_test
    ADD CONSTRAINT sharepoint_access_test_pkey PRIMARY KEY (id);


--
-- Name: staff staff_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff
    ADD CONSTRAINT staff_pkey PRIMARY KEY (id);


--
-- Name: staff_review staff_review_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff_review
    ADD CONSTRAINT staff_review_pkey PRIMARY KEY (id);


--
-- Name: staff_role staff_role_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff_role
    ADD CONSTRAINT staff_role_pkey PRIMARY KEY (id);


--
-- Name: audit_logs_action_created_at_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX audit_logs_action_created_at_idx ON public.audit_logs USING btree (action, created_at DESC);


--
-- Name: audit_logs_created_at_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX audit_logs_created_at_idx ON public.audit_logs USING btree (created_at DESC);


--
-- Name: audit_logs_faculty_id_created_at_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX audit_logs_faculty_id_created_at_idx ON public.audit_logs USING btree (faculty_id, created_at DESC);


--
-- Name: audit_logs_role_id_created_at_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX audit_logs_role_id_created_at_idx ON public.audit_logs USING btree (role_id, created_at DESC);


--
-- Name: audit_logs_staff_id_created_at_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX audit_logs_staff_id_created_at_idx ON public.audit_logs USING btree (staff_id, created_at DESC);


--
-- Name: audit_logs_table_row_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX audit_logs_table_row_idx ON public.audit_logs USING btree (table_name, row_id);


--
-- Name: audit_logs_unusual_created_at_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX audit_logs_unusual_created_at_idx ON public.audit_logs USING btree (created_at DESC) WHERE is_unusual;


--
-- Name: auth_session_expires_at_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_session_expires_at_idx ON public.auth_session USING btree (expires_at);


--
-- Name: auth_session_subject_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_session_subject_idx ON public.auth_session USING btree (subject);


--
-- Name: banner_conflict_one_open; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX banner_conflict_one_open ON public.banner_conflict USING btree (kind, banner_id, field) WHERE ((status)::text = 'open'::text);


--
-- Name: banner_conflict_status_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX banner_conflict_status_idx ON public.banner_conflict USING btree (status, resolution);


--
-- Name: banner_sync_run_started_at_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX banner_sync_run_started_at_idx ON public.banner_sync_run USING btree (trigger, started_at DESC);


--
-- Name: dossier_folder_child_name; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX dossier_folder_child_name ON public.dossier_folder USING btree (parent_id, lower((name)::text)) WHERE (parent_id IS NOT NULL);


--
-- Name: dossier_folder_root_name; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX dossier_folder_root_name ON public.dossier_folder USING btree (dossier_id, category_id, lower((name)::text)) WHERE (parent_id IS NULL);


--
-- Name: dossier_return_note_dossier_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX dossier_return_note_dossier_idx ON public.dossier_return_note USING btree (dossier_id, created_at DESC);


--
-- Name: email_message_pending_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX email_message_pending_idx ON public.email_message USING btree (delivery, recipient_email) WHERE (status = 'pending'::text);


--
-- Name: faculty_email_lower_key; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX faculty_email_lower_key ON public.faculty USING btree (lower((email)::text));


--
-- Name: faculty_office_one_chair; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX faculty_office_one_chair ON public.faculty_office USING btree (faculty_id, department) WHERE (((office)::text = 'department_chair'::text) AND (ended_on IS NULL));


--
-- Name: faculty_office_one_dean; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX faculty_office_one_dean ON public.faculty_office USING btree (division) WHERE (((office)::text = 'division_dean'::text) AND (ended_on IS NULL));


--
-- Name: faculty_storage_folder_key; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX faculty_storage_folder_key ON public.faculty USING btree (lower((storage_folder)::text));


--
-- Name: staff_email_lower_key; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX staff_email_lower_key ON public.staff USING btree (lower((email)::text));


--
-- Name: staff_role_one_active; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX staff_role_one_active ON public.staff_role USING btree (staff_id, role_id) WHERE (revoked_at IS NULL);


--
-- Name: staff_role_role_id_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX staff_role_role_id_idx ON public.staff_role USING btree (role_id) WHERE (revoked_at IS NULL);


--
-- Name: uq_comprehensive_review_additional; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_comprehensive_review_additional ON public.comprehensive_review USING btree (review_id, owner_faculty_id) WHERE ((kind)::text = 'additional'::text);


--
-- Name: uq_comprehensive_review_group; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_comprehensive_review_group ON public.comprehensive_review USING btree (review_id) WHERE ((kind)::text = 'group'::text);


--
-- Name: audit_logs trg_audit_logs_append_only; Type: TRIGGER; Schema: public; Owner: -
--

CREATE TRIGGER trg_audit_logs_append_only BEFORE DELETE OR UPDATE ON public.audit_logs FOR EACH ROW EXECUTE FUNCTION public.reject_audit_logs_mutation();


--
-- Name: audit_logs audit_logs_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_logs
    ADD CONSTRAINT audit_logs_faculty_id_fkey FOREIGN KEY (faculty_id) REFERENCES public.faculty(id) ON DELETE SET NULL;


--
-- Name: audit_logs audit_logs_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_logs
    ADD CONSTRAINT audit_logs_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.role(id) ON DELETE SET NULL;


--
-- Name: audit_logs audit_logs_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.audit_logs
    ADD CONSTRAINT audit_logs_staff_id_fkey FOREIGN KEY (staff_id) REFERENCES public.staff(id) ON DELETE SET NULL;


--
-- Name: auth_session auth_session_active_dossier_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_session
    ADD CONSTRAINT auth_session_active_dossier_id_fkey FOREIGN KEY (active_dossier_id) REFERENCES public.dossier(id) ON DELETE SET NULL;


--
-- Name: auth_session auth_session_active_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_session
    ADD CONSTRAINT auth_session_active_faculty_id_fkey FOREIGN KEY (active_faculty_id) REFERENCES public.faculty(id) ON DELETE SET NULL;


--
-- Name: auth_session auth_session_active_review_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_session
    ADD CONSTRAINT auth_session_active_review_id_fkey FOREIGN KEY (active_review_id) REFERENCES public.review(id) ON DELETE SET NULL;


--
-- Name: auth_session auth_session_active_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_session
    ADD CONSTRAINT auth_session_active_staff_id_fkey FOREIGN KEY (active_staff_id) REFERENCES public.staff(id) ON DELETE SET NULL;


--
-- Name: banner_conflict banner_conflict_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.banner_conflict
    ADD CONSTRAINT banner_conflict_faculty_id_fkey FOREIGN KEY (faculty_id) REFERENCES public.faculty(id);


--
-- Name: banner_conflict banner_conflict_resolved_by_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.banner_conflict
    ADD CONSTRAINT banner_conflict_resolved_by_staff_id_fkey FOREIGN KEY (resolved_by_staff_id) REFERENCES public.staff(id);


--
-- Name: comprehensive_review comprehensive_review_created_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprehensive_review
    ADD CONSTRAINT comprehensive_review_created_by_faculty_id_fkey FOREIGN KEY (created_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: comprehensive_review comprehensive_review_doc_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprehensive_review
    ADD CONSTRAINT comprehensive_review_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES public.doc(id);


--
-- Name: comprehensive_review comprehensive_review_owner_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprehensive_review
    ADD CONSTRAINT comprehensive_review_owner_faculty_id_fkey FOREIGN KEY (owner_faculty_id) REFERENCES public.faculty(id);


--
-- Name: comprehensive_review comprehensive_review_review_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprehensive_review
    ADD CONSTRAINT comprehensive_review_review_id_fkey FOREIGN KEY (review_id) REFERENCES public.review(id);


--
-- Name: comprehensive_review comprehensive_review_updated_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprehensive_review
    ADD CONSTRAINT comprehensive_review_updated_by_faculty_id_fkey FOREIGN KEY (updated_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: course_observation course_observation_created_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.course_observation
    ADD CONSTRAINT course_observation_created_by_faculty_id_fkey FOREIGN KEY (created_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: course_observation course_observation_doc_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.course_observation
    ADD CONSTRAINT course_observation_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES public.doc(id);


--
-- Name: course_observation_evidence course_observation_evidence_course_observation_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.course_observation_evidence
    ADD CONSTRAINT course_observation_evidence_course_observation_id_fkey FOREIGN KEY (course_observation_id) REFERENCES public.course_observation(id) ON DELETE CASCADE;


--
-- Name: course_observation_evidence course_observation_evidence_created_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.course_observation_evidence
    ADD CONSTRAINT course_observation_evidence_created_by_faculty_id_fkey FOREIGN KEY (created_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: course_observation_evidence course_observation_evidence_doc_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.course_observation_evidence
    ADD CONSTRAINT course_observation_evidence_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES public.doc(id);


--
-- Name: course_observation course_observation_fac_review_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.course_observation
    ADD CONSTRAINT course_observation_fac_review_id_fkey FOREIGN KEY (fac_review_id) REFERENCES public.fac_review(id);


--
-- Name: course_observation course_observation_updated_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.course_observation
    ADD CONSTRAINT course_observation_updated_by_faculty_id_fkey FOREIGN KEY (updated_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: doc doc_category_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc
    ADD CONSTRAINT doc_category_id_fkey FOREIGN KEY (category_id) REFERENCES public.dossier_category(id);


--
-- Name: doc doc_created_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc
    ADD CONSTRAINT doc_created_by_faculty_id_fkey FOREIGN KEY (created_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: doc doc_doctype_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc
    ADD CONSTRAINT doc_doctype_id_fkey FOREIGN KEY (doctype_id) REFERENCES public.doc_type(id);


--
-- Name: doc doc_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc
    ADD CONSTRAINT doc_faculty_id_fkey FOREIGN KEY (faculty_id) REFERENCES public.faculty(id);


--
-- Name: doc doc_folder_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc
    ADD CONSTRAINT doc_folder_id_fkey FOREIGN KEY (folder_id) REFERENCES public.dossier_folder(id);


--
-- Name: doc_review doc_review_created_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc_review
    ADD CONSTRAINT doc_review_created_by_faculty_id_fkey FOREIGN KEY (created_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: doc_review doc_review_doc_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc_review
    ADD CONSTRAINT doc_review_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES public.doc(id);


--
-- Name: doc_review doc_review_response_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc_review
    ADD CONSTRAINT doc_review_response_id_fkey FOREIGN KEY (response_id) REFERENCES public.response(id);


--
-- Name: doc_review doc_review_review_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc_review
    ADD CONSTRAINT doc_review_review_id_fkey FOREIGN KEY (review_id) REFERENCES public.review(id);


--
-- Name: doc_review doc_review_updated_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc_review
    ADD CONSTRAINT doc_review_updated_by_faculty_id_fkey FOREIGN KEY (updated_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: doc doc_updated_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.doc
    ADD CONSTRAINT doc_updated_by_faculty_id_fkey FOREIGN KEY (updated_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: dossier dossier_aa_decided_by_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier
    ADD CONSTRAINT dossier_aa_decided_by_staff_id_fkey FOREIGN KEY (aa_decided_by_staff_id) REFERENCES public.staff(id);


--
-- Name: dossier_doc dossier_doc_doc_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_doc
    ADD CONSTRAINT dossier_doc_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES public.doc(id);


--
-- Name: dossier_doc dossier_doc_dossier_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_doc
    ADD CONSTRAINT dossier_doc_dossier_id_fkey FOREIGN KEY (dossier_id) REFERENCES public.dossier(id);


--
-- Name: dossier dossier_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier
    ADD CONSTRAINT dossier_faculty_id_fkey FOREIGN KEY (faculty_id) REFERENCES public.faculty(id);


--
-- Name: dossier_folder dossier_folder_category_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_folder
    ADD CONSTRAINT dossier_folder_category_id_fkey FOREIGN KEY (category_id) REFERENCES public.dossier_category(id);


--
-- Name: dossier_folder dossier_folder_dossier_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_folder
    ADD CONSTRAINT dossier_folder_dossier_id_fkey FOREIGN KEY (dossier_id) REFERENCES public.dossier(id);


--
-- Name: dossier_folder dossier_folder_parent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_folder
    ADD CONSTRAINT dossier_folder_parent_id_fkey FOREIGN KEY (parent_id) REFERENCES public.dossier_folder(id);


--
-- Name: dossier_return_note dossier_return_note_dossier_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_return_note
    ADD CONSTRAINT dossier_return_note_dossier_id_fkey FOREIGN KEY (dossier_id) REFERENCES public.dossier(id) ON DELETE CASCADE;


--
-- Name: dossier_return_note dossier_return_note_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dossier_return_note
    ADD CONSTRAINT dossier_return_note_staff_id_fkey FOREIGN KEY (staff_id) REFERENCES public.staff(id);


--
-- Name: email_message email_message_review_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_message
    ADD CONSTRAINT email_message_review_id_fkey FOREIGN KEY (review_id) REFERENCES public.review(id) ON DELETE SET NULL;


--
-- Name: email_message email_message_summary_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_message
    ADD CONSTRAINT email_message_summary_id_fkey FOREIGN KEY (summary_id) REFERENCES public.email_summary(id) ON DELETE SET NULL;


--
-- Name: email_setting email_setting_updated_by_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.email_setting
    ADD CONSTRAINT email_setting_updated_by_staff_id_fkey FOREIGN KEY (updated_by_staff_id) REFERENCES public.staff(id) ON DELETE SET NULL;


--
-- Name: fac_review fac_review_fac_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fac_review
    ADD CONSTRAINT fac_review_fac_id_fkey FOREIGN KEY (fac_id) REFERENCES public.faculty(id);


--
-- Name: fac_review fac_review_review_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fac_review
    ADD CONSTRAINT fac_review_review_id_fkey FOREIGN KEY (review_id) REFERENCES public.review(id);


--
-- Name: fac_review fac_review_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.fac_review
    ADD CONSTRAINT fac_review_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.role(id);


--
-- Name: faculty_field_sync faculty_field_sync_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty_field_sync
    ADD CONSTRAINT faculty_field_sync_faculty_id_fkey FOREIGN KEY (faculty_id) REFERENCES public.faculty(id);


--
-- Name: faculty_field_sync faculty_field_sync_updated_by_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty_field_sync
    ADD CONSTRAINT faculty_field_sync_updated_by_staff_id_fkey FOREIGN KEY (updated_by_staff_id) REFERENCES public.staff(id);


--
-- Name: faculty_office faculty_office_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty_office
    ADD CONSTRAINT faculty_office_faculty_id_fkey FOREIGN KEY (faculty_id) REFERENCES public.faculty(id);


--
-- Name: faculty_record_field faculty_record_field_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty_record_field
    ADD CONSTRAINT faculty_record_field_faculty_id_fkey FOREIGN KEY (faculty_id) REFERENCES public.faculty(id);


--
-- Name: faculty_record_field faculty_record_field_updated_by_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty_record_field
    ADD CONSTRAINT faculty_record_field_updated_by_staff_id_fkey FOREIGN KEY (updated_by_staff_id) REFERENCES public.staff(id);


--
-- Name: faculty faculty_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.faculty
    ADD CONSTRAINT faculty_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.role(id);


--
-- Name: response response_created_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.response
    ADD CONSTRAINT response_created_by_faculty_id_fkey FOREIGN KEY (created_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: response response_updated_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.response
    ADD CONSTRAINT response_updated_by_faculty_id_fkey FOREIGN KEY (updated_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: review review_created_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review
    ADD CONSTRAINT review_created_by_faculty_id_fkey FOREIGN KEY (created_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: review review_created_by_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review
    ADD CONSTRAINT review_created_by_staff_id_fkey FOREIGN KEY (created_by_staff_id) REFERENCES public.staff(id);


--
-- Name: review review_dossier_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review
    ADD CONSTRAINT review_dossier_id_fkey FOREIGN KEY (dossier_id) REFERENCES public.dossier(id);


--
-- Name: review review_ended_early_by_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review
    ADD CONSTRAINT review_ended_early_by_staff_id_fkey FOREIGN KEY (ended_early_by_staff_id) REFERENCES public.staff(id);


--
-- Name: review_folder_grant review_folder_grant_review_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review_folder_grant
    ADD CONSTRAINT review_folder_grant_review_id_fkey FOREIGN KEY (review_id) REFERENCES public.review(id);


--
-- Name: review review_type_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review
    ADD CONSTRAINT review_type_id_fkey FOREIGN KEY (type_id) REFERENCES public.review_type(id);


--
-- Name: review review_updated_by_faculty_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review
    ADD CONSTRAINT review_updated_by_faculty_id_fkey FOREIGN KEY (updated_by_faculty_id) REFERENCES public.faculty(id);


--
-- Name: review review_updated_by_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.review
    ADD CONSTRAINT review_updated_by_staff_id_fkey FOREIGN KEY (updated_by_staff_id) REFERENCES public.staff(id);


--
-- Name: staff_review staff_review_review_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff_review
    ADD CONSTRAINT staff_review_review_id_fkey FOREIGN KEY (review_id) REFERENCES public.review(id);


--
-- Name: staff_review staff_review_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff_review
    ADD CONSTRAINT staff_review_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.role(id);


--
-- Name: staff_review staff_review_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff_review
    ADD CONSTRAINT staff_review_staff_id_fkey FOREIGN KEY (staff_id) REFERENCES public.staff(id);


--
-- Name: staff_role staff_role_granted_by_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff_role
    ADD CONSTRAINT staff_role_granted_by_staff_id_fkey FOREIGN KEY (granted_by_staff_id) REFERENCES public.staff(id);


--
-- Name: staff staff_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff
    ADD CONSTRAINT staff_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.role(id);


--
-- Name: staff_role staff_role_revoked_by_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff_role
    ADD CONSTRAINT staff_role_revoked_by_staff_id_fkey FOREIGN KEY (revoked_by_staff_id) REFERENCES public.staff(id);


--
-- Name: staff_role staff_role_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff_role
    ADD CONSTRAINT staff_role_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.role(id);


--
-- Name: staff_role staff_role_staff_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.staff_role
    ADD CONSTRAINT staff_role_staff_id_fkey FOREIGN KEY (staff_id) REFERENCES public.staff(id);


--
-- PostgreSQL database dump complete
--


