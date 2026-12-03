import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  ActivityIndicator, Alert, FlatList, Image, KeyboardAvoidingView, Modal,
  Platform, Pressable, RefreshControl, SafeAreaView, ScrollView, StatusBar,
  StyleSheet, Text, TextInput, View, useWindowDimensions,
} from 'react-native';
import { StatusBar as ExpoStatusBar } from 'expo-status-bar';

const API_URL = (process.env.EXPO_PUBLIC_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');
const COLORS = {
  ink: '#17251F', muted: '#718078', green: '#183D32', green2: '#285A49',
  gold: '#C99B55', paper: '#F6F4EE', white: '#FFFFFF', line: '#E7E5DD',
  pale: '#EAF0E9', red: '#A43D35',
};

async function api(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: { Accept: 'application/json', ...(options.headers || {}) },
  });
  const raw = await response.text();
  let data = {};
  try { data = raw ? JSON.parse(raw) : {}; } catch { data = {}; }
  if (!response.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail.map((e) => e.msg).join(' ')
      : data.detail || `Erro HTTP ${response.status}`;
    throw new Error(detail);
  }
  return data;
}

function notify(title, message) {
  if (Platform.OS === 'web' && typeof globalThis.alert === 'function') {
    globalThis.alert(`${title}\n\n${message}`);
    return;
  }
  Alert.alert(title, message);
}

function confirmAction(title, message, onConfirm) {
  if (Platform.OS === 'web' && typeof globalThis.confirm === 'function') {
    if (globalThis.confirm(`${title}\n\n${message}`)) onConfirm();
    return;
  }
  Alert.alert(title, message, [
    { text: 'Cancelar', style: 'cancel' },
    { text: 'Excluir', style: 'destructive', onPress: onConfirm },
  ]);
}

function initials(name = '') {
  return name.split(' ').filter(Boolean).slice(0, 2).map((part) => part[0]).join('').toUpperCase();
}

function Cover({ uri, title, large = false, compact = false }) {
  const [failed, setFailed] = useState(false);
  const dims = large ? styles.coverLarge : compact ? styles.coverCompact : styles.cover;
  if (uri && !failed) return <Image source={{ uri }} style={dims} resizeMode="contain" onError={() => setFailed(true)} />;
  return <View style={[dims, styles.coverFallback]}><Text style={styles.coverFallbackMark}>L</Text><Text style={styles.coverFallbackText} numberOfLines={3}>{title}</Text></View>;
}

function AuthorAvatar({ author, large = false }) {
  const [failed, setFailed] = useState(false);
  const style = large ? styles.avatarLarge : styles.avatar;
  if (author?.imagem_url && !failed) return <Image source={{ uri: author.imagem_url }} style={style} onError={() => setFailed(true)} />;
  return <View style={[style, styles.avatarFallback]}><Text style={large ? styles.avatarInitialsLarge : styles.avatarInitials}>{initials(author?.nome)}</Text></View>;
}

function Field({ label, value, onChangeText, placeholder, multiline = false, keyboardType, secureTextEntry = false }) {
  return <View style={styles.fieldWrap}><Text style={styles.fieldLabel}>{label}</Text><TextInput
    value={value} onChangeText={onChangeText} placeholder={placeholder || label}
    placeholderTextColor="#9AA49D" multiline={multiline} keyboardType={keyboardType}
    secureTextEntry={secureTextEntry} autoCapitalize={secureTextEntry ? 'none' : 'sentences'}
    style={[styles.input, multiline && styles.inputMultiline]}
  /></View>;
}

function ActionButton({ title, onPress, variant = 'primary', disabled = false, small = false }) {
  return <Pressable disabled={disabled} onPress={onPress} style={({ pressed }) => [
    styles.button, styles[`button_${variant}`], small && styles.buttonSmall,
    disabled && styles.buttonDisabled, pressed && !disabled && { opacity: 0.82, transform: [{ scale: 0.99 }] },
  ]}><Text style={[styles.buttonText, styles[`buttonText_${variant}`], small && styles.buttonTextSmall]}>{title}</Text></Pressable>;
}

function SectionHeader({ eyebrow, title, subtitle, right }) {
  return <View style={styles.sectionHeader}><View style={{ flex: 1 }}>{eyebrow ? <Text style={styles.eyebrow}>{eyebrow}</Text> : null}<Text style={styles.sectionTitle}>{title}</Text>{subtitle ? <Text style={styles.sectionSubtitle}>{subtitle}</Text> : null}</View>{right}</View>;
}

export default function App() {
  const { width } = useWindowDimensions();
  const columns = width >= 1100 ? 4 : width >= 760 ? 3 : 2;
  const [tab, setTab] = useState('livros');
  const [livros, setLivros] = useState([]);
  const [autores, setAutores] = useState([]);
  const [busca, setBusca] = useState('');
  const [carregando, setCarregando] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [erro, setErro] = useState('');
  const [selectedBook, setSelectedBook] = useState(null);
  const [selectedAuthor, setSelectedAuthor] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [adminModal, setAdminModal] = useState(false);
  const [adminPanel, setAdminPanel] = useState(false);
  const [password, setPassword] = useState('');
  const [adminPassword, setAdminPassword] = useState('');
  const [passwordError, setPasswordError] = useState('');
  const [busy, setBusy] = useState(false);
  const [formVisible, setFormVisible] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState({ titulo: '', autor: '', ano: '', categoria: '', imagem_url: '', sinopse: '' });
  const [adminBookSearch, setAdminBookSearch] = useState('');
  const [adminAuthorSearch, setAdminAuthorSearch] = useState('');
  const [adminTab, setAdminTab] = useState('livros');
  const [authorFormVisible, setAuthorFormVisible] = useState(false);
  const [authorEditing, setAuthorEditing] = useState(null);
  const [authorForm, setAuthorForm] = useState({ nome: '', nacionalidade: '', nascimento: '', falecimento: '', imagem_url: '', biografia: '' });

  const loadData = useCallback(async (quiet = false) => {
    if (!quiet) setCarregando(true);
    setErro('');
    try {
      const [bookData, authorData] = await Promise.all([api('/livros'), api('/autores')]);
      setLivros(Array.isArray(bookData.livros) ? bookData.livros : []);
      setAutores(Array.isArray(authorData.autores) ? authorData.autores : []);
    } catch (err) {
      setErro(err.message || 'Não foi possível conectar à API.');
    } finally { setCarregando(false); setRefreshing(false); }
  }, []);

  useEffect(() => { loadData(); }, [loadData]);

  const filteredBooks = useMemo(() => {
    const q = busca.trim().toLocaleLowerCase('pt-BR');
    return livros.filter((b) => `${b.titulo} ${b.autor} ${b.categoria}`.toLocaleLowerCase('pt-BR').includes(q));
  }, [livros, busca]);

  const filteredAuthors = useMemo(() => {
    const q = busca.trim().toLocaleLowerCase('pt-BR');
    return autores.filter((a) => `${a.nome} ${a.nacionalidade || ''}`.toLocaleLowerCase('pt-BR').includes(q));
  }, [autores, busca]);

  async function openBook(book) {
    setSelectedBook(book);
    setDetailLoading(true);
    try {
      const fresh = await api(`/livros/${book.id}`);
      setSelectedBook(fresh);
    } catch (err) {
      notify('Não foi possível consultar a obra', err.message);
      setSelectedBook(null);
    } finally { setDetailLoading(false); }
  }

  async function openAuthor(author) {
    setSelectedAuthor(author);
    try {
      const fresh = await api(`/autores/${author.id}`);
      setSelectedAuthor(fresh);
    } catch (err) {
      notify('Não foi possível consultar o autor', err.message);
      setSelectedAuthor(null);
    }
  }

  function openCreate() {
    setAdminPanel(false);
    setEditing(null);
    setForm({ titulo: '', autor: '', ano: '', categoria: '', imagem_url: '', sinopse: '' });
    setFormVisible(true);
  }

  function openEdit(book) {
    setAdminPanel(false);
    setEditing(book);
    setForm({ titulo: book.titulo || '', autor: book.autor || '', ano: String(book.ano || ''), categoria: book.categoria || '', imagem_url: book.imagem_url || '', sinopse: book.sinopse || '' });
    setSelectedBook(null);
    setFormVisible(true);
  }

  async function verifyAdmin() {
    if (!password.trim()) { setPasswordError('Digite a senha administrativa.'); return; }
    setBusy(true); setPasswordError('');
    try {
      await api('/admin/verificar', { method: 'POST', headers: { 'X-Admin-Password': password.trim() } });
      setAdminPassword(password.trim()); setPassword(''); setAdminModal(false); setAdminPanel(true);
    } catch (err) { setPasswordError(err.message || 'Não foi possível validar a senha.'); }
    finally { setBusy(false); }
  }

  async function saveBook() {
    const year = Number(form.ano);

    if (!form.titulo.trim() || !form.autor.trim() || !form.categoria.trim() || !form.sinopse.trim()) {
      notify('Campos obrigatórios', 'Preencha título, autor, ano, categoria e uma sinopse detalhada.');
      return;
    }

    if (form.sinopse.trim().length < 100) {
      notify('Sinopse muito curta', 'Escreva pelo menos 100 caracteres para apresentar a obra com contexto.');
      return;
    }

    if (!Number.isInteger(year) || year < 1 || year > 2100) {
      notify('Ano inválido', 'Informe um ano entre 1 e 2100.');
      return;
    }

    if (form.imagem_url.trim() && !/^https?:\/\//i.test(form.imagem_url.trim())) {
      notify('Imagem inválida', 'A URL deve começar com http:// ou https://.');
      return;
    }

    const payload = {
      ...form,
      titulo: form.titulo.trim(),
      autor: form.autor.trim(),
      categoria: form.categoria.trim(),
      ano: year,
      imagem_url: form.imagem_url.trim() || null,
      sinopse: form.sinopse.trim()
    };

    setBusy(true);

    try {
      const resposta = await api(editing ? `/livros/${editing.id}` : '/livros', {
        method: editing ? 'PUT' : 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Admin-Password': adminPassword
        },
        body: JSON.stringify(payload),
      });

      setFormVisible(false);
      setAdminPanel(true);
      setAdminTab('livros');
      setAdminBookSearch('');

      await loadData(true);

      if (resposta.autor_generico_criado) {
        notify(
          'Perfil de autor criado',
          'Como esse autor ainda não estava cadastrado, criamos um perfil genérico. Acesse a área de Autores e edite o perfil para adicionar as informações corretas do autor real.'
        );
      } else {
        notify(
          'Biblioteca atualizada',
          editing
            ? 'As informações do livro foram salvas.'
            : 'O livro foi adicionado ao acervo.'
        );
      }

    } catch (err) {
      notify('Não foi possível salvar', err.message);
    } finally {
      setBusy(false);
    }
  }

  function deleteBook(book) {
    confirmAction(
      'Excluir livro',
      `Deseja remover “${book.titulo}” do acervo? Esta ação não pode ser desfeita.`,
      async () => {
        setBusy(true);
        try {
          await api(`/livros/${book.id}`, {
            method: 'DELETE',
            headers: { 'X-Admin-Password': adminPassword },
          });
          setAdminPanel(true);
          setAdminTab('livros');
          setSelectedBook(null);
          setAdminBookSearch('');
          await loadData(true);
          notify('Livro excluído', 'O registro foi removido com sucesso.');
        } catch (err) {
          notify('Erro ao excluir', err.message || 'Não foi possível excluir o livro.');
        } finally {
          setBusy(false);
        }
      },
    );
  }

  function openAuthorCreate() {
    setAuthorEditing(null);
    setAuthorForm({ nome: '', nacionalidade: '', nascimento: '', falecimento: '', imagem_url: '', biografia: '' });
    setAuthorFormVisible(true);
  }

  function openAuthorEdit(author) {
    setAuthorEditing(author);
    setAuthorForm({ nome: author.nome || '', nacionalidade: author.nacionalidade || '', nascimento: author.nascimento || '', falecimento: author.falecimento || '', imagem_url: author.imagem_url || '', biografia: author.biografia || '' });
    setAuthorFormVisible(true);
  }

  async function saveAuthor() {
    if (authorForm.nome.trim().length < 2 || authorForm.biografia.trim().length < 40) {
      notify('Dados incompletos', 'Informe o nome e uma biografia com pelo menos 40 caracteres.'); return;
    }

    if (authorForm.imagem_url.trim() && !/^https?:\/\//i.test(authorForm.imagem_url.trim())) {
      notify('Imagem inválida', 'A URL deve começar com http:// ou https://.'); return;
    }

    setBusy(true);
    try {
      const payload = {
        ...authorForm,
        nome: authorForm.nome.trim(),
        nacionalidade: authorForm.nacionalidade.trim() || null,
        nascimento: authorForm.nascimento.trim() || null,
        falecimento: authorForm.falecimento.trim() || null,
        imagem_url: authorForm.imagem_url.trim() || null,
        biografia: authorForm.biografia.trim()
      };

      await api(authorEditing ? `/autores/${authorEditing.id}` : '/autores', {
        method: authorEditing ? 'PUT' : 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Admin-Password': adminPassword
        },
        body: JSON.stringify(payload)
      });

      setAuthorFormVisible(false);
      setAdminPanel(true);
      setAdminTab('autores');
      setAdminAuthorSearch('');
      await loadData(true);
      notify('Autores atualizados', authorEditing ? 'Os dados do autor foram salvos.' : 'O autor foi cadastrado.');
    } catch (err) {
      notify('Não foi possível salvar o autor', err.message);
    } finally {
      setBusy(false);
    }
  }

  function deleteAuthor(author) {
    confirmAction(
      'Excluir autor',
      `Deseja excluir ${author.nome}? Autores vinculados a livros não podem ser excluídos.`,
      async () => {
        setBusy(true);
        try {
          await api(`/autores/${author.id}`, {
            method: 'DELETE',
            headers: { 'X-Admin-Password': adminPassword },
          });
          setAdminPanel(true);
          setAdminTab('autores');
          setSelectedAuthor(null);
          setAdminAuthorSearch('');
          await loadData(true);
          notify('Autor excluído', 'O registro foi removido.');
        } catch (err) {
          notify('Não foi possível excluir', err.message || 'Verifique se o autor ainda possui livros vinculados.');
        } finally {
          setBusy(false);
        }
      },
    );
  }

  function logoutAdmin() {
    setAdminPanel(false);
    setAdminPassword('');
    setPassword('');
    setAdminBookSearch('');
    setAdminAuthorSearch('');
  }

  const listHeader = tab === 'livros'
    ? <SectionHeader eyebrow="" title="Encontre sua próxima leitura" subtitle={`${livros.length} obras disponíveis no catálogo`} />
    : <SectionHeader eyebrow="" title="Autores que marcaram a literatura" subtitle={`${autores.length} trajetórias para conhecer`} />;

  function renderBook({ item }) {
    return <Pressable onPress={() => openBook(item)} style={({ pressed }) => [styles.bookCard, pressed && { opacity: 0.9 }]}>
      <Cover uri={item.imagem_url} title={item.titulo} />
      <View style={styles.bookInfo}>
        <Text style={styles.bookCategory}>{item.categoria}</Text>
        <Text style={styles.bookTitle} numberOfLines={2}>{item.titulo}</Text>
        <Text style={styles.bookAuthor} numberOfLines={1}>{item.autor}</Text>
        <Text style={styles.bookYear}>{item.ano}</Text>
      </View>
    </Pressable>;
  }

  function renderAuthor({ item }) {
    return <Pressable onPress={() => openAuthor(item)} style={({ pressed }) => [styles.authorCard, pressed && { opacity: 0.9 }]}>
      <AuthorAvatar author={item} />
      <View style={styles.authorCardText}>
        <Text style={styles.authorName}>{item.nome}</Text>
        <Text style={styles.authorOrigin}>{item.nacionalidade || 'Nacionalidade não informada'}{item.nascimento ? ` · ${item.nascimento.slice(-4)}` : ''}</Text>
        <Text style={styles.authorBooks}>{item.quantidade_livros || 0} {(item.quantidade_livros || 0) === 1 ? 'obra no acervo' : 'obras no acervo'}</Text>
      </View>
      <Text style={styles.chevron}>›</Text>
    </Pressable>;
  }

  const visibleBooksAdmin = livros.filter((b) => `${b.titulo} ${b.autor}`.toLowerCase().includes(adminBookSearch.toLowerCase()));
  const visibleAuthorsAdmin = autores.filter((a) => a.nome.toLowerCase().includes(adminAuthorSearch.toLowerCase()));

  return <SafeAreaView style={styles.safe}>
    <ExpoStatusBar style="light" />
    <StatusBar barStyle="light-content" backgroundColor={COLORS.green} />

    <View style={styles.topBar}>
      <View style={styles.brandLine}>
        <View style={styles.brandMark}><Text style={styles.brandMarkText}>B</Text></View>
        <View>
          <Text style={styles.brandName}>ENTRELINHAS</Text>
          <Text style={styles.brandSub}>BIBLIOTECA & CULTURA</Text>
        </View>
      </View>
      <Pressable onPress={() => { setPassword(''); setPasswordError(''); setAdminModal(true); }} style={styles.adminButton}>
        <Text style={styles.adminButtonText}>Área administrativa</Text>
      </Pressable>
    </View>

    <View style={styles.hero}>
      <Text style={styles.heroKicker}>UM UNIVERSO EM CADA PÁGINA</Text>
      <Text style={styles.heroCopy}>Explore grandes obras, descubra novas leituras e conheça quem está por trás de cada história.</Text>
      <View style={styles.heroOrnament}>
        <View style={styles.heroLine} />
        <Text style={styles.heroStar}>*</Text>
        <View style={styles.heroLine} />
      </View>
    </View>

    <View style={styles.main}>
      <View style={styles.tabs}>
        <Pressable onPress={() => { setTab('livros'); setBusca(''); }} style={[styles.tab, tab === 'livros' && styles.tabActive]}>
          <Text style={[styles.tabText, tab === 'livros' && styles.tabTextActive]}>▤  Livros</Text>
        </Pressable>
        <Pressable onPress={() => { setTab('autores'); setBusca(''); }} style={[styles.tab, tab === 'autores' && styles.tabActive]}>
          <Text style={[styles.tabText, tab === 'autores' && styles.tabTextActive]}>♙  Autores</Text>
        </Pressable>
      </View>

      <View style={styles.searchBox}>
        <Text style={styles.searchIcon}>⌕</Text>
        <TextInput value={busca} onChangeText={setBusca} placeholder={tab === 'livros' ? 'Buscar por título, autor ou categoria...' : 'Buscar um autor...'} placeholderTextColor="#8B968F" style={styles.searchInput} />
        <Pressable onPress={() => setBusca('')}><Text style={styles.clearSearch}>×</Text></Pressable>
      </View>

      {carregando ? (
        <View style={styles.centerState}>
          <ActivityIndicator size="large" color={COLORS.green2} />
          <Text style={styles.stateText}>Preparando o acervo...</Text>
        </View>
      ) : erro ? (
        <View style={styles.centerState}>
          <Text style={styles.errorTitle}>Não foi possível carregar a biblioteca</Text>
          <Text style={styles.stateText}>{erro}</Text>
          <ActionButton title="Tentar novamente" onPress={() => loadData()} />
        </View>
      ) : (
        <FlatList
          key={`${tab}-${columns}`}
          data={tab === 'livros' ? filteredBooks : filteredAuthors}
          keyExtractor={(item) => String(item.id || item.nome)}
          numColumns={tab === 'livros' ? columns : 1}
          renderItem={tab === 'livros' ? renderBook : renderAuthor}
          ListHeaderComponent={listHeader}
          ListEmptyComponent={<View style={styles.empty}><Text style={styles.emptyTitle}>Nada por aqui ainda</Text><Text style={styles.stateText}>Tente outro termo de pesquisa.</Text></View>}
          contentContainerStyle={styles.listContent}
          columnWrapperStyle={tab === 'livros' ? styles.bookRow : undefined}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={() => { setRefreshing(true); loadData(true); }} tintColor={COLORS.green2} />}
        />
      )}
    </View>

    <View style={styles.footer}><Text style={styles.footerText}>ENTRELINHAS  ·  UM CONVITE À LEITURA</Text></View>

    <Modal visible={!!selectedBook} animationType="slide" onRequestClose={() => setSelectedBook(null)}>
      <SafeAreaView style={styles.modalSafe}>
        <View style={styles.modalTop}>
          <Text style={styles.modalEyebrowLarge}>FICHA DA OBRA</Text>
          <Pressable onPress={() => setSelectedBook(null)} style={styles.closeButton}><Text style={styles.closeText}>×</Text></Pressable>
        </View>
        {detailLoading ? (
          <View style={styles.centerState}>
            <ActivityIndicator size="large" color={COLORS.green2} />
            <Text style={styles.stateText}>Consultando a obra na API...</Text>
          </View>
        ) : selectedBook && (
          <ScrollView contentContainerStyle={styles.detailContent}>
            <View style={styles.bookDetailHero}>
              <Cover uri={selectedBook.imagem_url} title={selectedBook.titulo} large />
              <View style={styles.detailMeta}>
                <Text style={styles.bookCategory}>{selectedBook.categoria}</Text>
                <Text style={styles.detailTitle}>{selectedBook.titulo}</Text>
                <Text style={styles.detailAuthor}>{selectedBook.autor}</Text>
                <Text style={styles.detailYear}>Publicado em {selectedBook.ano}</Text>
              </View>
            </View>
            <View style={styles.detailRule} />
            <Text style={styles.detailSectionTitle}>Sobre esta obra</Text>
            <Text style={styles.synopsis}>{selectedBook.sinopse || 'Sinopse ainda não cadastrada.'}</Text>
            <View style={styles.detailRule} />
            <Text style={styles.detailSectionTitle}>Sobre o autor</Text>
            <Pressable onPress={() => {
              const a = autores.find((x) => x.id === selectedBook.autor_id || x.nome === selectedBook.autor);
              if (a) { setSelectedBook(null); setSelectedAuthor(a); }
            }} style={styles.authorInline}>
              <View style={styles.authorMini}><Text style={styles.authorMiniText}>{initials(selectedBook.autor)}</Text></View>
              <View style={{ flex: 1 }}>
                <Text style={styles.authorName}>{selectedBook.autor}</Text>
                <Text style={styles.authorOrigin}>Conheça a trajetória e as obras</Text>
              </View>
              <Text style={styles.chevron}>›</Text>
            </Pressable>
          </ScrollView>
        )}
      </SafeAreaView>
    </Modal>

    <Modal visible={!!selectedAuthor} animationType="slide" onRequestClose={() => setSelectedAuthor(null)}>
      <SafeAreaView style={styles.modalSafe}>
        <View style={styles.modalTop}>
          <Text style={styles.modalEyebrowLarge}>PERFIL DO AUTOR</Text>
          <Pressable onPress={() => setSelectedAuthor(null)} style={styles.closeButton}><Text style={styles.closeText}>×</Text></Pressable>
        </View>
        {selectedAuthor && (
          <ScrollView contentContainerStyle={styles.detailContent}>
            <View style={styles.authorHero}>
              <AuthorAvatar author={selectedAuthor} large />
              <Text style={styles.detailTitle}>{selectedAuthor.nome}</Text>
              <Text style={styles.authorOrigin}>{selectedAuthor.nacionalidade || 'Nacionalidade não informada'}</Text>
              <Text style={styles.detailYear}>{selectedAuthor.nascimento || 'Data não informada'}{selectedAuthor.falecimento ? ` — ${selectedAuthor.falecimento}` : ' —'}</Text>
            </View>
            <View style={styles.detailRule} />
            <Text style={styles.detailSectionTitle}>Vida, obra e processo criativo</Text>
            {(selectedAuthor.biografia || '').split(/\n\s*\n/).filter(Boolean).map((paragraph, index) => <Text key={index} style={styles.synopsis}>{paragraph}</Text>)}
            <View style={styles.detailRule} />
            <Text style={styles.detailSectionTitle}>Obras presentes no acervo</Text>
            <View style={styles.authorWorksGrid}>
              {livros.filter((b) => b.autor_id === selectedAuthor.id || b.autor === selectedAuthor.nome).map((book) => (
                <Pressable key={book.id} style={styles.bookCard} onPress={() => { setSelectedAuthor(null); openBook(book); }}>
                  <Cover uri={book.imagem_url} title={book.titulo} />
                  <View style={styles.bookInfo}>
                    <Text style={styles.bookCategory}>{book.categoria}</Text>
                    <Text style={styles.bookTitle} numberOfLines={2}>{book.titulo}</Text>
                    <Text style={styles.bookYear}>{book.ano}</Text>
                  </View>
                </Pressable>
              ))}
            </View>
          </ScrollView>
        )}
      </SafeAreaView>
    </Modal>

    <Modal visible={adminModal} transparent animationType="fade" onRequestClose={() => setAdminModal(false)}>
      <View style={styles.overlay}>
        <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={styles.dialogWrap}>
          <View style={styles.dialog}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 14, marginBottom: 5 }}>
              <View style={styles.dialogIcon}><Text style={styles.dialogIconText}>⌑</Text></View>
              <Text style={[styles.dialogTitle, { flex: 1 }]}>Acesso restrito</Text>
            </View>
            <Text style={styles.dialogCopy}>A administração é protegida. Informe a senha para cadastrar, editar ou excluir livros e autores.</Text>
            <Field label="Senha administrativa" value={password} onChangeText={setPassword} placeholder="Digite a senha" secureTextEntry />
            {passwordError ? <Text style={styles.inlineError}>{passwordError}</Text> : null}
            <ActionButton title={busy ? 'Verificando...' : 'Entrar na administração'} onPress={verifyAdmin} disabled={busy} />
            <ActionButton title="Cancelar" variant="ghost" onPress={() => setAdminModal(false)} />
          </View>
        </KeyboardAvoidingView>
      </View>
    </Modal>

    <Modal visible={adminPanel} animationType="slide" onRequestClose={logoutAdmin}>
      <SafeAreaView style={styles.modalSafe}>
        <View style={styles.modalTop}>
          <View><Text style={styles.adminHeading}>Gerenciar acervo</Text></View>
          <Pressable onPress={logoutAdmin} style={styles.closeButton}><Text style={styles.closeText}>×</Text></Pressable>
        </View>
        <ScrollView contentContainerStyle={styles.adminContent}>
          <Text style={styles.adminIntro}>As alterações são enviadas diretamente à API e atualizam o catálogo de livros e autores.</Text>
          <View style={styles.tabs}>
            <Pressable onPress={() => setAdminTab('livros')} style={[styles.tab, adminTab === 'livros' && styles.tabActive]}>
              <Text style={[styles.tabText, adminTab === 'livros' && styles.tabTextActive]}>▤  Livros</Text>
            </Pressable>
            <Pressable onPress={() => setAdminTab('autores')} style={[styles.tab, adminTab === 'autores' && styles.tabActive]}>
              <Text style={[styles.tabText, adminTab === 'autores' && styles.tabTextActive]}>♙  Autores</Text>
            </Pressable>
          </View>

          {adminTab === 'livros' ? (
            <>
              <ActionButton title="＋  Adicionar novo livro" onPress={openCreate} />
              <View style={styles.adminSearch}>
                <TextInput value={adminBookSearch} onChangeText={setAdminBookSearch} placeholder="Buscar livro por título ou autor" placeholderTextColor="#8B968F" style={styles.searchInput} />
              </View>
              <View style={styles.adminBooksGrid}>
                {visibleBooksAdmin.map((book) => (
                  <View key={book.id} style={styles.adminBookCard}>
                    <Cover uri={book.imagem_url} title={book.titulo} />
                    <View style={styles.bookInfo}>
                      <Text style={styles.bookCategory}>{book.categoria}</Text>
                      <Text style={styles.bookTitle} numberOfLines={2}>{book.titulo}</Text>
                      <Text style={styles.bookAuthor} numberOfLines={1}>{book.autor}</Text>
                      <Text style={styles.bookYear}>{book.ano}</Text>
                      <View style={styles.adminActions}>
                        <Pressable onPress={() => openEdit(book)} style={styles.editAction}><Text style={styles.editActionText}>Editar</Text></Pressable>
                        <Pressable onPress={() => deleteBook(book)} style={styles.deleteAction}><Text style={styles.deleteActionText}>Excluir</Text></Pressable>
                      </View>
                    </View>
                  </View>
                ))}
              </View>
            </>
          ) : (
            <>
              <Text style={styles.adminSectionTitle}>Autores ({autores.length})</Text>
              <ActionButton title="＋  Adicionar autor" onPress={openAuthorCreate} />
              <View style={styles.adminSearch}>
                <TextInput value={adminAuthorSearch} onChangeText={setAdminAuthorSearch} placeholder="Buscar autor para editar ou excluir" placeholderTextColor="#8B968F" style={styles.searchInput} />
              </View>
              {visibleAuthorsAdmin.map((author) => (
                <View key={author.id} style={styles.authorCard}>
                  <AuthorAvatar author={author} />
                  <View style={styles.authorCardText}>
                    <Text style={styles.authorName}>{author.nome}</Text>
                    <Text style={styles.authorOrigin}>{author.nacionalidade || 'Nacionalidade não informada'}</Text>
                    <Text style={styles.authorBooks}>{author.quantidade_livros || 0} {(author.quantidade_livros || 0) === 1 ? 'obra no acervo' : 'obras no acervo'}</Text>
                    <View style={styles.adminActions}>
                      <Pressable onPress={() => openAuthorEdit(author)} style={styles.editAction}><Text style={styles.editActionText}>Editar</Text></Pressable>
                      <Pressable onPress={() => deleteAuthor(author)} style={styles.deleteAction}><Text style={styles.deleteActionText}>Excluir</Text></Pressable>
                    </View>
                  </View>
                </View>
              ))}
            </>
          )}
        </ScrollView>
      </SafeAreaView>
    </Modal>

    <Modal visible={authorFormVisible} animationType="slide" onRequestClose={() => setAuthorFormVisible(false)}>
      <SafeAreaView style={styles.modalSafe}>
        <View style={styles.modalTop}>
          <View>
            <Text style={styles.modalEyebrow}>ADMINISTRAÇÃO</Text>
            <Text style={styles.adminHeading}>{authorEditing ? 'Editar autor' : 'Adicionar autor'}</Text>
          </View>
          <Pressable onPress={() => setAuthorFormVisible(false)} style={styles.closeButton}><Text style={styles.closeText}>×</Text></Pressable>
        </View>
        <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
          <ScrollView contentContainerStyle={styles.formContent}>
            <Text style={styles.formIntro}>Cadastre informações biográficas verificadas sobre a trajetória e o processo criativo do autor.</Text>
            <Field label="Nome completo" value={authorForm.nome} onChangeText={(v) => setAuthorForm({ ...authorForm, nome: v })} />
            <Field label="Nacionalidade" value={authorForm.nacionalidade} onChangeText={(v) => setAuthorForm({ ...authorForm, nacionalidade: v })} />
            <Field label="Nascimento" value={authorForm.nascimento} onChangeText={(v) => setAuthorForm({ ...authorForm, nascimento: v })} placeholder="Ex.: 1839" />
            <Field label="Falecimento (opcional)" value={authorForm.falecimento} onChangeText={(v) => setAuthorForm({ ...authorForm, falecimento: v })} />
            <Field label="URL da imagem (opcional)" value={authorForm.imagem_url} onChangeText={(v) => setAuthorForm({ ...authorForm, imagem_url: v })} placeholder="https://..." />
            <Field label="Biografia" value={authorForm.biografia} onChangeText={(v) => setAuthorForm({ ...authorForm, biografia: v })} multiline placeholder="Escreva uma biografia com pelo menos 40 caracteres..." />
            <ActionButton title={busy ? 'Salvando...' : authorEditing ? 'Salvar alterações' : 'Cadastrar autor'} onPress={saveAuthor} disabled={busy} />
            <ActionButton title="Cancelar" variant="ghost" onPress={() => setAuthorFormVisible(false)} />
          </ScrollView>
        </KeyboardAvoidingView>
      </SafeAreaView>
    </Modal>

    <Modal visible={formVisible} animationType="slide" onRequestClose={() => setFormVisible(false)}>
      <SafeAreaView style={styles.modalSafe}>
        <View style={styles.modalTop}>
          <View>
            <Text style={styles.modalEyebrow}>ACERVO</Text>
            <Text style={styles.adminHeading}>{editing ? 'Editar livro' : 'Adicionar livro'}</Text>
          </View>
          <Pressable onPress={() => setFormVisible(false)} style={styles.closeButton}><Text style={styles.closeText}>×</Text></Pressable>
        </View>
        <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
          <ScrollView contentContainerStyle={styles.formContent}>
            <Text style={styles.formIntro}>Preencha os dados da obra. Uma boa sinopse ajuda o leitor a entender o contexto, os personagens e os temas do livro.</Text>
            <Field label="Título" value={form.titulo} onChangeText={(v) => setForm({ ...form, titulo: v })} />
            <Field label="Autor" value={form.autor} onChangeText={(v) => setForm({ ...form, autor: v })} />
            <View style={styles.formRow}>
              <View style={{ flex: 0.7 }}>
                <Field label="Ano de publicação" value={form.ano} onChangeText={(v) => setForm({ ...form, ano: v })} keyboardType="numeric" />
              </View>
              <View style={{ flex: 1 }}>
                <Field label="Categoria" value={form.categoria} onChangeText={(v) => setForm({ ...form, categoria: v })} />
              </View>
            </View>
            <Field label="URL da capa (opcional)" value={form.imagem_url} onChangeText={(v) => setForm({ ...form, imagem_url: v })} placeholder="https://..." />
            <Field label="Sinopse detalhada" value={form.sinopse} onChangeText={(v) => setForm({ ...form, sinopse: v })} multiline placeholder="Apresente o contexto, os personagens centrais, os conflitos e os temas da obra..." />
            <Text style={styles.helperText}>Prefira um texto autoral e informativo, com contexto suficiente para despertar interesse sem revelar o desfecho.</Text>
            <ActionButton title={busy ? 'Salvando...' : editing ? 'Salvar alterações' : 'Adicionar ao acervo'} onPress={saveBook} disabled={busy} />
            <ActionButton title="Cancelar" variant="ghost" onPress={() => setFormVisible(false)} />
          </ScrollView>
        </KeyboardAvoidingView>
      </SafeAreaView>
    </Modal>
  </SafeAreaView>;
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: COLORS.paper },
  topBar: { minHeight: 76, backgroundColor: COLORS.green, paddingHorizontal: 22, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  brandLine: { flexDirection: 'row', alignItems: 'center', gap: 11 }, brandMark: { width: 38, height: 38, borderRadius: 12, borderWidth: 1, borderColor: '#BFA06B', alignItems: 'center', justifyContent: 'center' }, brandMarkText: { color: '#E4C48C', fontSize: 23, fontFamily: Platform.OS === 'ios' ? 'Georgia' : 'serif' },
  brandName: { color: '#FFFDF7', fontSize: 14, letterSpacing: 2.5, fontWeight: '800' }, brandSub: { color: '#B9C9BF', fontSize: 8, letterSpacing: 2, marginTop: 3 },
  adminButton: { borderWidth: 1, borderColor: '#668276', paddingHorizontal: 12, paddingVertical: 9, borderRadius: 22, flexDirection: 'row', gap: 8, alignItems: 'center' }, adminButtonText: { color: '#F6F4EE', fontSize: 11, fontWeight: '600' },
  hero: { backgroundColor: COLORS.green, paddingHorizontal: 24, paddingTop: 13, paddingBottom: 14 }, heroKicker: { color: '#D5B77F', fontSize: 9, letterSpacing: 2.2, fontWeight: '700', textAlign: 'center' }, heroTitle: { color: '#FFFDF7', fontSize: 34, fontFamily: Platform.OS === 'ios' ? 'Georgia' : 'serif', marginTop: 9 }, heroCopy: { color: '#D0DDD5', fontSize: 13, lineHeight: 20, maxWidth: 540, marginTop: 8, textAlign: 'center', alignSelf: 'center' }, heroOrnament: { flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 12, marginTop: 18, width: 130, alignSelf: 'center' }, heroLine: { height: 1, flex: 1, backgroundColor: '#83A392' }, heroStar: { color: '#83A392', fontSize: 12 },
  main: { flex: 1, paddingHorizontal: 18 }, tabs: { flexDirection: 'row', borderBottomWidth: 1, borderBottomColor: COLORS.line, marginTop: 14, gap: 20 }, tab: { paddingVertical: 13, borderBottomWidth: 2, borderBottomColor: 'transparent' }, tabActive: { borderBottomColor: COLORS.gold }, tabText: { color: COLORS.muted, fontSize: 13, fontWeight: '600' }, tabTextActive: { color: COLORS.green },
  searchBox: { flexDirection: 'row', alignItems: 'center', backgroundColor: COLORS.white, borderWidth: 1, borderColor: COLORS.line, borderRadius: 12, paddingHorizontal: 13, marginTop: 15, marginBottom: 8, minHeight: 47 }, searchIcon: { fontSize: 24, color: COLORS.green2, marginRight: 9 }, searchInput: { flex: 1, color: COLORS.ink, fontSize: 13, paddingVertical: 10 }, clearSearch: { color: '#9AA49D', fontSize: 22, paddingHorizontal: 4 },
  listContent: { paddingBottom: 20 }, sectionHeader: { flexDirection: 'row', alignItems: 'flex-end', marginTop: 20, marginBottom: 16, gap: 10 }, eyebrow: { color: COLORS.gold, fontSize: 9, letterSpacing: 1.8, fontWeight: '800', marginBottom: 6 }, sectionTitle: { color: COLORS.ink, fontSize: 25, lineHeight: 30, fontFamily: Platform.OS === 'ios' ? 'Georgia' : 'serif' }, sectionSubtitle: { color: COLORS.muted, fontSize: 12, marginTop: 5 },
  bookRow: { gap: 13 }, bookCard: { flex: 1, backgroundColor: COLORS.white, borderRadius: 13, borderWidth: 1, borderColor: '#EAE8E1', overflow: 'hidden', marginBottom: 14, maxWidth: '50%' }, cover: { width: '100%', height: 176, backgroundColor: '#E9E5DA' }, coverLarge: { width: 126, height: 190, borderRadius: 8, backgroundColor: '#E9E5DA' }, coverCompact: { width: 64, height: 88, backgroundColor: '#E9E5DA', borderRadius: 6 }, coverFallback: { alignItems: 'center', justifyContent: 'center', padding: 13, backgroundColor: '#E5E9E1' }, coverFallbackMark: { color: '#789083', fontFamily: 'serif', fontSize: 42, opacity: 0.7 }, coverFallbackText: { color: COLORS.green, fontFamily: 'serif', fontSize: 12, textAlign: 'center', marginTop: 6 }, bookInfo: { padding: 11 }, bookCategory: { color: '#A47C42', textTransform: 'uppercase', fontSize: 8, letterSpacing: 1.2, fontWeight: '800' }, bookTitle: { color: COLORS.ink, fontSize: 13, lineHeight: 18, fontWeight: '700', marginTop: 5 }, bookAuthor: { color: COLORS.muted, fontSize: 11, marginTop: 5 }, bookYear: { color: '#9AA49D', fontSize: 10, marginTop: 6 },
  authorCard: { flexDirection: 'row', alignItems: 'center', backgroundColor: COLORS.white, borderRadius: 13, borderWidth: 1, borderColor: COLORS.line, padding: 13, marginBottom: 10, gap: 13 }, avatar: { width: 54, height: 54, borderRadius: 27, backgroundColor: '#E5E9E1' }, avatarLarge: { width: 104, height: 104, borderRadius: 52, backgroundColor: '#E5E9E1' }, avatarFallback: { alignItems: 'center', justifyContent: 'center', backgroundColor: '#E3EAE2', borderWidth: 1, borderColor: '#D2DED3' }, avatarInitials: { color: COLORS.green, fontSize: 17, fontFamily: 'serif' }, avatarInitialsLarge: { color: COLORS.green, fontSize: 30, fontFamily: 'serif' }, authorCardText: { flex: 1 }, authorName: { color: COLORS.ink, fontSize: 14, fontWeight: '700' }, authorOrigin: { color: COLORS.muted, fontSize: 11, marginTop: 4 }, authorBooks: { color: COLORS.green2, fontSize: 10, fontWeight: '700', marginTop: 7 }, chevron: { color: '#A0AAA2', fontSize: 26, paddingHorizontal: 4 },
  footer: { borderTopWidth: 1, borderTopColor: COLORS.line, paddingVertical: 10, alignItems: 'center', backgroundColor: COLORS.paper }, footerText: { color: '#9AA49D', fontSize: 8, letterSpacing: 1.8, fontWeight: '700' }, centerState: { flex: 1, alignItems: 'center', justifyContent: 'center', padding: 30, gap: 12 }, stateText: { color: COLORS.muted, textAlign: 'center', fontSize: 12, lineHeight: 19 }, errorTitle: { color: COLORS.ink, fontWeight: '700', fontSize: 16, textAlign: 'center' }, empty: { padding: 28, alignItems: 'center' }, emptyTitle: { fontFamily: 'serif', color: COLORS.ink, fontSize: 20, marginBottom: 7 },
  modalSafe: { flex: 1, backgroundColor: COLORS.paper }, modalTop: { backgroundColor: COLORS.green, paddingHorizontal: 20, paddingVertical: 16, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }, modalEyebrow: { color: '#D7B982', fontSize: 9, letterSpacing: 2, fontWeight: '800' }, modalEyebrowLarge: { color: '#D7B982', fontSize: 13, letterSpacing: 2, fontWeight: '800' }, closeButton: { width: 34, height: 34, borderRadius: 17, backgroundColor: '#315849', alignItems: 'center', justifyContent: 'center' }, closeText: { color: '#FFFDF7', fontSize: 25, lineHeight: 27 }, detailContent: { padding: 22, paddingBottom: 40 }, bookDetailHero: { flexDirection: 'row', gap: 18, alignItems: 'center', marginTop: 12 }, detailMeta: { flex: 1 }, detailTitle: { color: COLORS.ink, fontSize: 27, lineHeight: 32, fontFamily: Platform.OS === 'ios' ? 'Georgia' : 'serif', marginTop: 7 }, detailAuthor: { color: COLORS.green2, fontSize: 13, marginTop: 8, fontWeight: '600' }, detailYear: { color: COLORS.muted, fontSize: 11, marginTop: 6 }, detailRule: { height: 1, backgroundColor: COLORS.line, marginVertical: 22 }, detailSectionTitle: { color: COLORS.green, fontSize: 19, fontFamily: Platform.OS === 'ios' ? 'Georgia' : 'serif', marginBottom: 13 }, synopsis: { color: '#435149', fontSize: 14, lineHeight: 24, marginBottom: 14, textAlign: 'left' }, authorInline: { flexDirection: 'row', alignItems: 'center', backgroundColor: COLORS.white, padding: 12, borderRadius: 12, gap: 12 }, authorMini: { width: 42, height: 42, borderRadius: 21, backgroundColor: '#E3EAE2', alignItems: 'center', justifyContent: 'center' }, authorMiniText: { color: COLORS.green, fontFamily: 'serif', fontSize: 14 }, authorHero: { alignItems: 'center', paddingTop: 20, paddingBottom: 5 },
  overlay: { flex: 1, backgroundColor: 'rgba(12,25,19,0.62)', justifyContent: 'center', padding: 22 }, dialogWrap: { width: '100%', maxWidth: 430, alignSelf: 'center' }, dialog: { backgroundColor: COLORS.paper, borderRadius: 20, padding: 22 }, dialogIcon: { width: 48, height: 48, borderRadius: 16, backgroundColor: '#E3EAE2', alignItems: 'center', justifyContent: 'center',  }, dialogIconText: { color: COLORS.green, fontSize: 25 }, dialogTitle: { color: COLORS.ink, fontSize: 25, fontFamily: 'serif' }, dialogCopy: { color: COLORS.muted, fontSize: 12, lineHeight: 19, marginTop: 7, marginBottom: 18 }, fieldWrap: { marginBottom: 13 }, fieldLabel: { color: COLORS.green, fontSize: 11, fontWeight: '700', marginBottom: 6 }, input: { backgroundColor: COLORS.white, borderWidth: 1, borderColor: '#DFE3DC', borderRadius: 10, paddingHorizontal: 12, paddingVertical: 12, color: COLORS.ink, fontSize: 13, minHeight: 45, textAlignVertical: 'top' }, inputMultiline: { minHeight: 180, lineHeight: 20 }, inlineError: { color: COLORS.red, fontSize: 11, marginBottom: 9 },
  button: { borderRadius: 10, paddingHorizontal: 17, paddingVertical: 13, alignItems: 'center', justifyContent: 'center', marginTop: 8 }, button_primary: { backgroundColor: COLORS.green }, button_ghost: { backgroundColor: 'transparent', borderWidth: 1, borderColor: '#D9DED7' }, buttonText: { fontSize: 12, fontWeight: '800' }, buttonText_primary: { color: '#FFFDF7' }, buttonText_ghost: { color: COLORS.green }, buttonDisabled: { opacity: 0.55 }, buttonSmall: { paddingVertical: 8, paddingHorizontal: 11 }, buttonTextSmall: { fontSize: 10 },
  adminHeading: { color: '#FFFDF7', fontSize: 23, fontFamily: 'serif', marginTop: 4 }, adminSectionTitle: { color: COLORS.green, fontSize: 20, fontFamily: 'serif', marginTop: 12, marginBottom: 5 }, adminBooksGrid: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', columnGap: 10 }, adminBookCard: { width: '48%', maxWidth: '48%', flexGrow: 0, backgroundColor: COLORS.white, borderRadius: 13, borderWidth: 1, borderColor: '#EAE8E1', overflow: 'hidden', marginBottom: 14 }, authorWorksGrid: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' }, adminContent: { padding: 20, paddingBottom: 40 }, adminIntro: { color: COLORS.muted, fontSize: 12, lineHeight: 19, marginBottom: 14 }, adminSearch: { backgroundColor: COLORS.white, borderWidth: 1, borderColor: COLORS.line, borderRadius: 10, paddingHorizontal: 10, marginTop: 18, marginBottom: 8 }, adminBookRow: { flexDirection: 'row', backgroundColor: COLORS.white, padding: 10, borderRadius: 12, borderWidth: 1, borderColor: COLORS.line, gap: 12, marginTop: 9 }, adminActions: { flexDirection: 'row', gap: 9, marginTop: 8 }, editAction: { backgroundColor: COLORS.pale, borderRadius: 7, paddingHorizontal: 12, paddingVertical: 7 }, editActionText: { color: COLORS.green, fontSize: 10, fontWeight: '800' }, deleteAction: { backgroundColor: '#F8EAE7', borderRadius: 7, paddingHorizontal: 12, paddingVertical: 7 }, deleteActionText: { color: COLORS.red, fontSize: 10, fontWeight: '800' },
  formContent: { padding: 20, paddingBottom: 45 }, formIntro: { color: COLORS.muted, fontSize: 12, lineHeight: 19, marginBottom: 18 }, formRow: { flexDirection: 'row', gap: 12 }, helperText: { color: COLORS.muted, fontSize: 10, lineHeight: 16, marginTop: -5, marginBottom: 14 }, authorBookRow: { flexDirection: 'row', alignItems: 'center', backgroundColor: COLORS.white, padding: 10, borderRadius: 11, borderWidth: 1, borderColor: COLORS.line, gap: 12, marginBottom: 9 },
});
