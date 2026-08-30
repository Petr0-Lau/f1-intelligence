import { Ionicons } from '@expo/vector-icons';
import { useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import {
  ActivityIndicator,
  Linking,
  Pressable,
  SafeAreaView,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';

declare const process: { env: { EXPO_PUBLIC_API_URL?: string } };

type Section = 'today' | 'latest' | 'search';

type Story = {
  id: string;
  title_en: string;
  title_zh: string;
  summary_en: string;
  summary_zh: string;
  body_zh: string;
  status: string;
  category: string;
  story_type: 'STANDALONE' | 'DEVELOPING';
  timeline_enabled: boolean;
  source_count: number;
  last_updated_at: string;
  velocity: number;
  score: number;
  entities: string[];
};

type StoryDetail = Story & {
  timeline: Array<{
    event_type: string;
    significance: string;
    title_zh: string;
    description_zh: string;
    body_en: string;
    body_zh: string;
    event_time: string | null;
    occurred_at: string | null;
    created_at: string;
  }>;
  sources: Array<{
    source_name: string;
    tier: string;
    title: string;
    excerpt: string;
    url: string;
    published_at: string | null;
    relationship: string;
  }>;
};

type Feed = { section: string; items: Story[] };

type EditorialDraft = {
  id: string;
  story_id: string;
  provider_status: string;
  ready_to_publish: boolean;
  draft: {
    model: string;
    provider_status: string;
    title: string;
    dek: string;
    paragraphs: Array<{ text: string; source_ids: string[] }>;
  };
  audit: {
    ready_to_publish: boolean;
    blocking_reasons: string[];
    multi_source_research?: boolean;
    all_ai_stages_live?: boolean;
  };
};

const API_URL = process.env.EXPO_PUBLIC_API_URL ?? 'http://127.0.0.1:8765/api';
const RED = '#B42323';
const INK = '#161616';
const MUTED = '#6D6D6D';
const RULE = '#D9D9D6';
const PAPER = '#F7F7F5';
const GENERIC_HEURISTIC_TITLE = /(?:相关报道|合同谈判)出现新进展$/;

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_URL}${path}`);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json() as Promise<T>;
}

async function getOptionalJson<T>(path: string): Promise<T | null> {
  const response = await fetch(`${API_URL}${path}`);
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json() as Promise<T>;
}

function relativeTime(value: string): string {
  const date = new Date(value).getTime();
  if (Number.isNaN(date)) return '刚刚更新';
  const minutes = Math.max(0, Math.round((Date.now() - date) / 60000));
  if (minutes < 60) return `${minutes} 分钟前更新`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `${hours} 小时前更新`;
  return `${Math.round(hours / 24)} 天前更新`;
}

function statusLabel(status: string): string {
  return status.replaceAll('_', '-');
}

function hasGenericHeuristicTitle(story: Story): boolean {
  return GENERIC_HEURISTIC_TITLE.test(story.title_zh) && Boolean(story.title_en.trim());
}

function Masthead() {
  return (
    <View style={styles.masthead}>
      <View style={styles.mastheadRule} />
      <Text style={styles.mastheadKicker}>THE F1 INTELLIGENCE DESK</Text>
      <Text style={styles.appTitle}>F1 Intelligence</Text>
      <Text style={styles.mastheadSub}>FACTS · CONTEXT · RACING</Text>
      <View style={styles.mastheadRule} />
    </View>
  );
}

function PageHeader({ title }: { title: string }) {
  return (
    <View style={styles.pageHeader}>
      <Text style={styles.mastheadKicker}>F1 INTELLIGENCE</Text>
      <Text style={styles.appTitle}>{title}</Text>
    </View>
  );
}

function StoryCard({ story, onPress }: { story: Story; onPress: (id: string) => void }) {
  const showSourceHeadline = hasGenericHeuristicTitle(story);
  return (
    <Pressable accessibilityRole="button" onPress={() => onPress(story.id)} style={({ pressed }) => [styles.storyCard, pressed && styles.pressed]}>
      <View style={styles.cardBody}>
        <Text style={styles.status}>{statusLabel(story.status)}</Text>
        <Text style={styles.storyTitle}>{story.title_zh}</Text>
        <View style={styles.aiLabelRow}>
          <View style={styles.aiLabelRule} />
          <Text style={styles.aiLabel}>{showSourceHeadline ? '原始标题' : '导语'}</Text>
          <View style={styles.aiLabelRule} />
        </View>
        <Text numberOfLines={2} style={styles.storySummary}>{showSourceHeadline ? story.title_en : story.summary_zh}</Text>
        <View style={styles.entityRow}>
          <View style={styles.entityAccent} />
          <Text numberOfLines={1} style={styles.entityText}>{story.entities.slice(0, 2).join('  ·  ') || 'Formula 1'}</Text>
        </View>
      </View>
      <View style={styles.cardMeta}>
        <Text style={styles.sourceCount}>{story.source_count} 个来源</Text>
        <Text style={styles.updated}>{relativeTime(story.last_updated_at)}</Text>
      </View>
    </Pressable>
  );
}

function SectionHeading({ children }: { children: string }) {
  return <Text style={styles.sectionHeading}>{children}</Text>;
}

function FeedList({ title, stories, onPress, compact = false }: { title: string; stories: Story[]; onPress: (id: string) => void; compact?: boolean }) {
  return (
    <View style={styles.section}>
      <SectionHeading>{title}</SectionHeading>
      {stories.length === 0 ? <Text style={styles.empty}>暂无内容</Text> : stories.map((story) => (
        <StoryCard key={story.id} story={story} onPress={onPress} />
      ))}
    </View>
  );
}

function TodayScreen({ onOpen }: { onOpen: (id: string) => void }) {
  const [feeds, setFeeds] = useState<{ top: Feed; developing: Feed; latest: Feed } | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      getJson<Feed>('/stories?section=today&limit=5'),
      getJson<Feed>('/stories?section=developing&limit=3'),
      getJson<Feed>('/stories?section=latest&limit=5'),
    ]).then(([top, developing, latest]) => setFeeds({ top, developing, latest })).catch((reason: Error) => setError(reason.message));
  }, []);

  if (error) return <ErrorState message={error} />;
  if (!feeds) return <LoadingState />;
  return (
    <ScrollView contentContainerStyle={styles.content}>
      <Masthead />
      <FeedList title="TOP STORIES" stories={feeds.top.items} onPress={onOpen} />
      <FeedList title="DEVELOPING" stories={feeds.developing.items} onPress={onOpen} />
      <FeedList title="LATEST" stories={feeds.latest.items} onPress={onOpen} compact />
    </ScrollView>
  );
}

function LatestScreen({ onOpen }: { onOpen: (id: string) => void }) {
  const [feed, setFeed] = useState<Feed | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => { getJson<Feed>('/stories?section=latest&limit=50').then(setFeed).catch((reason: Error) => setError(reason.message)); }, []);
  if (error) return <ErrorState message={error} />;
  if (!feed) return <LoadingState />;
  return <ScrollView contentContainerStyle={styles.content}><PageHeader title="Latest" /><FeedList title="LATEST" stories={feed.items} onPress={onOpen} compact /></ScrollView>;
}

function SearchScreen({ onOpen }: { onOpen: (id: string) => void }) {
  const [query, setQuery] = useState('');
  const [items, setItems] = useState<Story[]>([]);
  const [error, setError] = useState<string | null>(null);
  const submit = () => {
    if (query.trim().length < 2) return;
    setError(null);
    getJson<{ items: Story[] }>(`/search?q=${encodeURIComponent(query.trim())}&limit=30`).then((result) => setItems(result.items)).catch((reason: Error) => setError(reason.message));
  };
  return (
    <ScrollView contentContainerStyle={styles.content}>
      <PageHeader title="Search" />
      <View style={styles.searchBox}>
        <Ionicons color={MUTED} name="search-outline" size={20} />
        <TextInput accessibilityLabel="Search Stories, drivers or teams" onChangeText={setQuery} onSubmitEditing={submit} placeholder="搜索 Story、车手或车队" placeholderTextColor="#898989" returnKeyType="search" style={styles.searchInput} value={query} />
      </View>
      {error ? <ErrorState message={error} /> : <FeedList title={query ? `RESULTS FOR “${query.toUpperCase()}”` : 'SEARCH'} stories={items} onPress={onOpen} compact />}
    </ScrollView>
  );
}

function StoryDetailScreen({ storyId, onBack }: { storyId: string; onBack: () => void }) {
  const [story, setStory] = useState<StoryDetail | null>(null);
  const [editorialDraft, setEditorialDraft] = useState<EditorialDraft | null>(null);
  const [draftLoading, setDraftLoading] = useState(false);
  const [draftError, setDraftError] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    setEditorialDraft(null);
    setDraftError(null);
    Promise.all([
      getJson<StoryDetail>(`/stories/${storyId}`),
      getOptionalJson<EditorialDraft>(`/stories/${storyId}/editorial-draft`).catch(() => null),
    ]).then(([nextStory, nextDraft]) => {
      setStory(nextStory);
      setEditorialDraft(nextDraft);
    }).catch((reason: Error) => setError(reason.message));
  }, [storyId]);

  const generateEditorialDraft = () => {
    setDraftLoading(true);
    setDraftError(null);
    fetch(`${API_URL}/stories/${storyId}/editorial-draft?supporting_limit=4`, { method: 'POST' })
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json() as Promise<EditorialDraft>;
      })
      .then(setEditorialDraft)
      .catch((reason: Error) => setDraftError(reason.message))
      .finally(() => setDraftLoading(false));
  };
  if (error) return <ErrorState message={error} />;
  if (!story) return <LoadingState />;
  return (
    <View style={styles.detailRoot}>
      <View style={styles.detailNav}><Pressable accessibilityRole="button" accessibilityLabel="返回 Today" onPress={onBack} style={styles.backButton}><Ionicons color={RED} name="chevron-back" size={24} /><Text style={styles.backText}>Today</Text></Pressable><Text style={styles.detailNavTitle}>Story</Text><View style={styles.navSpacer} /></View>
      <ScrollView contentContainerStyle={styles.detailContent}>
        <Text style={styles.detailTitle}>{story.title_zh}</Text>
        <Text style={styles.status}>{statusLabel(story.status)}</Text>
        <Text style={styles.detailDate}>{relativeTime(story.last_updated_at)}</Text>
        <View style={styles.aiBrief}>
          <Text style={styles.aiBriefLabel}>导语</Text>
          <Text style={styles.aiBriefText}>{story.summary_zh}</Text>
        </View>
        <DetailSection title="正文">
          {story.body_zh.split(/\n{2,}/).filter(Boolean).map((paragraph, index) => <Text key={`body-${index}`} style={styles.bodyParagraph}>{paragraph}</Text>)}
        </DetailSection>
        <DetailSection title="AI ORIGINAL DRAFT">
          {editorialDraft ? (
            <View style={styles.editorialDraft}>
              <Text style={styles.draftStatus}>{editorialDraft.draft.provider_status.toUpperCase()} · {editorialDraft.draft.model}</Text>
              <Text style={styles.draftTitle}>{editorialDraft.draft.title}</Text>
              <Text style={styles.draftDek}>{editorialDraft.draft.dek}</Text>
              {editorialDraft.draft.paragraphs.map((paragraph, index) => <Text key={`${editorialDraft.id}-${index}`} style={styles.draftParagraph}>{paragraph.text}</Text>)}
              <Text style={[styles.draftAudit, editorialDraft.audit.ready_to_publish ? styles.draftAuditPass : styles.draftAuditBlocked]}>
                {editorialDraft.audit.ready_to_publish ? '已通过发布前审计' : `待人工审阅：${editorialDraft.audit.blocking_reasons.join('；') || '存在未通过的编辑审计'}`}
              </Text>
            </View>
          ) : (
            <View style={styles.draftEmpty}>
              <Text style={styles.detailBody}>按事实包和独立大纲生成原创编辑稿，不复制完整外部文章。</Text>
              {draftError ? <Text style={styles.draftError}>生成失败：{draftError}</Text> : null}
              <Pressable accessibilityRole="button" disabled={draftLoading} onPress={generateEditorialDraft} style={styles.generateDraftButton}>
                {draftLoading ? <ActivityIndicator color={PAPER} /> : <Text style={styles.generateDraftText}>生成 AI 原创编辑稿</Text>}
              </Pressable>
            </View>
          )}
        </DetailSection>
        <DetailSection title="SOURCE PREVIEW">
          {story.sources.map((source) => (
            <View key={`${source.source_name}-${source.url}`} style={styles.sourcePreview}>
              <Text style={styles.sourceName}>{source.source_name}</Text>
              <Text style={styles.sourceTitle}>{source.title}</Text>
              <Text style={styles.previewText}>{source.excerpt || '该来源未提供可展示的文章预览。'}</Text>
              <Pressable accessibilityRole="link" onPress={() => Linking.openURL(source.url)} style={styles.openOriginalButton}>
                <Text style={styles.openOriginal}>阅读原文 ↗</Text>
              </Pressable>
            </View>
          ))}
        </DetailSection>
        {story.status !== 'CONFIRMED' ? <DetailSection title="NOT CONFIRMED"><Text style={styles.detailBody}>原始报道的具体细节仍需更多来源或官方信息确认。</Text></DetailSection> : null}
        {story.timeline_enabled && story.timeline.length > 0 ? <DetailSection title="TIMELINE"><View style={styles.timeline}>{story.timeline.map((event, index) => <View key={`${event.created_at ?? index}`} style={styles.timelineRow}><View style={styles.timelineDot} /><Text style={styles.timelineTime}>{event.event_time ? new Date(event.event_time).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) : '—'}</Text><View style={styles.timelineCopy}><Text style={styles.timelineEventTitle}>{event.title_zh || event.body_zh}</Text><Text style={styles.timelineText}>{event.description_zh || event.body_zh}</Text><Text style={styles.timelineSignificance}>{event.significance}</Text></View></View>)}</View></DetailSection> : null}
        <DetailSection title="SOURCES">{story.sources.map((source) => <Pressable accessibilityRole="link" key={`${source.source_name}-${source.url}`} onPress={() => Linking.openURL(source.url)} style={styles.sourceRow}><View style={styles.sourceNameWrap}><Text style={styles.sourceName}>{source.source_name}</Text><Text style={styles.sourceTier}>{source.tier}</Text></View><Text style={styles.openOriginal}>阅读原文 ↗</Text></Pressable>)}</DetailSection>
      </ScrollView>
    </View>
  );
}

function DetailSection({ title, children }: { title: string; children: ReactNode }) {
  return <View style={styles.detailSection}><Text style={styles.detailHeading}>{title}</Text>{children}</View>;
}

function LoadingState() { return <View style={styles.state}><ActivityIndicator color={RED} /><Text style={styles.stateText}>正在读取实时情报…</Text></View>; }
function ErrorState({ message }: { message: string }) { return <View style={styles.state}><Ionicons color={RED} name="cloud-offline-outline" size={28} /><Text style={styles.stateTitle}>暂时无法连接情报服务</Text><Text style={styles.stateText}>{message}</Text><Text style={styles.stateHint}>请确认后端已启动后重试。</Text></View>; }

export default function App() {
  const [section, setSection] = useState<Section>('today');
  const [storyId, setStoryId] = useState<string | null>(null);
  const openStory = (id: string) => setStoryId(id);
  if (storyId) return <SafeAreaView style={styles.safe}><StoryDetailScreen storyId={storyId} onBack={() => setStoryId(null)} /></SafeAreaView>;
  return (
    <SafeAreaView style={styles.safe}>
      <View style={styles.screen}>{section === 'today' && <TodayScreen onOpen={openStory} />}{section === 'latest' && <LatestScreen onOpen={openStory} />}{section === 'search' && <SearchScreen onOpen={openStory} />}</View>
      <View style={styles.bottomNav}>{([['today', 'Today', 'newspaper-outline'], ['latest', 'Latest', 'time-outline'], ['search', 'Search', 'search-outline']] as const).map(([key, label, icon]) => <Pressable accessibilityRole="tab" accessibilityState={{ selected: section === key }} key={key} onPress={() => setSection(key)} style={styles.navItem}><Ionicons color={section === key ? RED : MUTED} name={icon} size={25} /><Text style={[styles.navLabel, section === key && styles.navLabelActive]}>{label}</Text></Pressable>)}</View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: PAPER },
  screen: { alignItems: 'center', flex: 1, width: '100%' },
  content: { alignSelf: 'center', maxWidth: 920, paddingBottom: 34, paddingHorizontal: 20, width: '100%' },
  masthead: { alignItems: 'center', paddingBottom: 8, paddingTop: 20, width: '100%' },
  mastheadRule: { backgroundColor: RED, height: 4, marginVertical: 10, maxWidth: 820, width: '100%' },
  mastheadKicker: { color: RED, fontSize: 11, fontWeight: '800', letterSpacing: 2.1, textAlign: 'center' },
  mastheadSub: { color: MUTED, fontSize: 11, letterSpacing: 2.2, marginTop: 2, textAlign: 'center' },
  pageHeader: { alignItems: 'center', borderBottomColor: RULE, borderBottomWidth: 1, marginBottom: 4, paddingBottom: 18, paddingTop: 22, width: '100%' },
  appTitle: { color: INK, fontFamily: 'Georgia', fontSize: 34, fontWeight: '700', marginBottom: 8, textAlign: 'center' },
  section: { alignSelf: 'center', borderTopColor: RULE, borderTopWidth: 1, marginTop: 22, maxWidth: 820, paddingTop: 14, width: '100%' },
  sectionHeading: { color: INK, fontSize: 15, fontWeight: '800', letterSpacing: 1.2, marginBottom: 12, textAlign: 'left' },
  storyCard: { alignSelf: 'center', backgroundColor: '#FBFBFA', borderColor: RULE, borderRadius: 0, borderWidth: 1, flexDirection: 'column', marginBottom: 12, maxWidth: 820, overflow: 'hidden', width: '100%' },
  pressed: { opacity: 0.7 },
  cardBody: { padding: 18 },
  cardMeta: { alignItems: 'center', borderTopColor: RULE, borderTopWidth: 1, flexDirection: 'row', justifyContent: 'flex-start', paddingHorizontal: 18, paddingVertical: 11, width: '100%' },
  status: { color: RED, fontSize: 13, fontWeight: '800', letterSpacing: 0.7, marginBottom: 8, textAlign: 'center' },
  storyTitle: { color: INK, fontFamily: 'Georgia', fontSize: 21, fontWeight: '700', lineHeight: 28, maxWidth: 700, textAlign: 'left' },
  aiLabelRow: { alignItems: 'center', flexDirection: 'row', marginTop: 14, width: '100%' },
  aiLabelRule: { backgroundColor: '#C9C6BF', flex: 1, height: 1 },
  aiLabel: { color: RED, fontSize: 11, fontWeight: '800', letterSpacing: 1.3, marginHorizontal: 10 },
  storySummary: { color: '#4A4A4A', fontSize: 14, lineHeight: 21, marginTop: 7, maxWidth: 620, textAlign: 'left' },
  entityRow: { alignItems: 'center', flexDirection: 'row', justifyContent: 'flex-start', marginTop: 13, maxWidth: 600 },
  entityAccent: { backgroundColor: RED, height: 17, marginRight: 9, width: 3 },
  entityText: { color: INK, fontSize: 13, textAlign: 'left' },
  sourceCount: { color: '#555', fontSize: 13, lineHeight: 20 },
  updated: { color: MUTED, fontSize: 12, lineHeight: 18, marginLeft: 12 },
  empty: { color: MUTED, paddingVertical: 24, textAlign: 'center' },
  state: { alignItems: 'center', flex: 1, justifyContent: 'center', padding: 30 },
  stateTitle: { color: INK, fontSize: 18, fontWeight: '700', marginTop: 12 },
  stateText: { color: MUTED, fontSize: 14, lineHeight: 21, marginTop: 10, textAlign: 'center' },
  stateHint: { color: RED, fontSize: 13, marginTop: 12 },
  bottomNav: { backgroundColor: PAPER, borderTopColor: RULE, borderTopWidth: 1, flexDirection: 'row', paddingBottom: 5, paddingTop: 9 },
  navItem: { alignItems: 'center', flex: 1, gap: 3 },
  navLabel: { color: MUTED, fontSize: 12 },
  navLabelActive: { color: RED, fontWeight: '700' },
  searchBox: { alignItems: 'center', backgroundColor: '#FFFFFF', borderColor: RULE, borderRadius: 7, borderWidth: 1, flexDirection: 'row', paddingHorizontal: 14 },
  searchInput: { color: INK, flex: 1, fontSize: 16, paddingHorizontal: 10, paddingVertical: 13 },
  detailRoot: { alignSelf: 'center', flex: 1, maxWidth: 920, width: '100%' },
  detailNav: { alignItems: 'center', borderBottomColor: RULE, borderBottomWidth: 1, flexDirection: 'row', justifyContent: 'space-between', minHeight: 52, paddingHorizontal: 13, width: '100%' },
  backButton: { alignItems: 'center', flexDirection: 'row', width: 85 },
  backText: { color: RED, fontSize: 16 },
  detailNavTitle: { color: INK, fontSize: 18, fontWeight: '800' },
  navSpacer: { width: 85 },
  detailContent: { alignItems: 'stretch', paddingBottom: 42, paddingHorizontal: 20, width: '100%' },
  detailTitle: { color: INK, fontFamily: 'Georgia', fontSize: 30, fontWeight: '700', lineHeight: 37, maxWidth: 760, textAlign: 'center' },
  detailDate: { color: MUTED, fontSize: 13, marginBottom: 17, marginTop: 6, textAlign: 'center' },
  aiBrief: { alignSelf: 'center', backgroundColor: '#EFEDE8', borderBottomColor: RULE, borderTopColor: RULE, borderBottomWidth: 1, borderTopWidth: 1, marginBottom: 3, maxWidth: 720, paddingHorizontal: 18, paddingVertical: 13, width: '100%' },
  aiBriefLabel: { color: RED, fontSize: 11, fontWeight: '800', letterSpacing: 1.4, marginBottom: 5, textAlign: 'left' },
  aiBriefText: { color: '#373737', fontSize: 15, lineHeight: 23, textAlign: 'left' },
  bodyParagraph: { color: '#272727', fontSize: 16, lineHeight: 27, marginBottom: 16, textAlign: 'left' },
  editorialDraft: { backgroundColor: '#FFFFFF', borderColor: RULE, borderWidth: 1, padding: 16 },
  draftStatus: { color: RED, fontSize: 11, fontWeight: '800', letterSpacing: 1.1, marginBottom: 9 },
  draftTitle: { color: INK, fontFamily: 'Georgia', fontSize: 24, fontWeight: '700', lineHeight: 31, textAlign: 'left' },
  draftDek: { color: '#4A4A4A', fontSize: 15, lineHeight: 23, marginTop: 9, textAlign: 'left' },
  draftParagraph: { color: '#272727', fontSize: 15, lineHeight: 25, marginTop: 16, textAlign: 'left' },
  draftAudit: { fontSize: 13, lineHeight: 20, marginTop: 17, textAlign: 'left' },
  draftAuditPass: { color: '#1C6B3C' },
  draftAuditBlocked: { color: RED },
  draftEmpty: { backgroundColor: '#EFEDE8', padding: 16 },
  draftError: { color: RED, fontSize: 13, marginTop: 10 },
  generateDraftButton: { alignItems: 'center', alignSelf: 'flex-start', backgroundColor: RED, marginTop: 14, minHeight: 42, justifyContent: 'center', paddingHorizontal: 16 },
  generateDraftText: { color: PAPER, fontSize: 14, fontWeight: '800' },
  detailSection: { borderBottomColor: RULE, borderBottomWidth: 1, paddingBottom: 18, paddingTop: 20, width: '100%' },
  detailHeading: { color: RED, fontSize: 14, fontWeight: '800', letterSpacing: 0.7, marginBottom: 9, textAlign: 'left' },
  detailBody: { color: '#313131', fontSize: 16, lineHeight: 25, textAlign: 'left' },
  sourcePreview: { alignItems: 'flex-start', borderTopColor: '#E5E5E2', borderTopWidth: 1, paddingVertical: 16, width: '100%' },
  sourceTitle: { color: MUTED, fontSize: 13, lineHeight: 19, marginTop: 4, maxWidth: 680, textAlign: 'left' },
  previewText: { color: '#313131', fontSize: 15, lineHeight: 24, marginTop: 10, maxWidth: 680, textAlign: 'left' },
  openOriginalButton: { marginTop: 10 },
  timeline: { borderLeftColor: '#B8B8B5', borderLeftWidth: 1, marginLeft: 7, paddingLeft: 15 },
  timelineRow: { flexDirection: 'row', marginBottom: 15, position: 'relative' },
  timelineDot: { backgroundColor: RED, borderRadius: 5, height: 10, left: -21, position: 'absolute', top: 4, width: 10 },
  timelineTime: { color: MUTED, fontSize: 13, width: 49 },
  timelineCopy: { flex: 1 },
  timelineEventTitle: { color: INK, fontSize: 15, fontWeight: '700', lineHeight: 21 },
  timelineText: { color: '#313131', fontSize: 14, lineHeight: 21, marginTop: 3 },
  timelineSignificance: { color: RED, fontSize: 11, fontWeight: '800', letterSpacing: 0.6, marginTop: 4 },
  sourceRow: { alignItems: 'flex-start', borderBottomColor: '#E5E5E2', borderBottomWidth: 1, flexDirection: 'column', justifyContent: 'center', paddingVertical: 12 },
  sourceNameWrap: { alignItems: 'flex-start' },
  sourceName: { color: INK, fontSize: 15, fontWeight: '700' },
  sourceTier: { color: MUTED, fontSize: 12, marginTop: 4 },
  openOriginal: { color: RED, fontSize: 13, fontWeight: '700' },
});
