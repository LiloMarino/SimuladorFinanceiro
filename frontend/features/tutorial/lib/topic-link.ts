import type { TopicId } from "@/shared/lib/tutorial-topic-ids";

/** Atalho para outro tópico no meio de um texto, com o id conferido pelo tipo; o `RichText` lê a marca. */
export const topicLink = (id: TopicId, label: string) => `[[${id}|${label}]]`;

/** Acha as marcas de `topicLink`; partido por ela, o texto alterna trecho, id e nome do atalho. */
export const TOPIC_LINK = /\[\[([a-z0-9-]+)\|([^\]]+)\]\]/;
