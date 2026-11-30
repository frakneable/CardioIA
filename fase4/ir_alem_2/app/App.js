import { useState } from 'react';
import { StatusBar } from 'expo-status-bar';
import * as ImagePicker from 'expo-image-picker';
import {
  ActivityIndicator, Image, KeyboardAvoidingView, Platform, Pressable,
  SafeAreaView, ScrollView, StyleSheet, Text, TextInput, View,
} from 'react-native';

import { classificar } from './src/api';

// No simulador do iPhone, "localhost" é o próprio Mac. No celular, troque
// pelo IP do computador na rede local (ex.: http://192.168.0.10:5050).
const SERVIDOR_PADRAO = 'http://localhost:5050';

const COR = { primaria: '#b03a48', positivo: '#c0392b', negativo: '#1e8449', texto: '#1c2430', suave: '#5b6675', borda: '#d9dee6', fundo: '#f5f7fa' };

export default function App() {
  const [servidor, setServidor] = useState(SERVIDOR_PADRAO);
  const [imagem, setImagem] = useState(null);
  const [resultado, setResultado] = useState(null);
  const [erro, setErro] = useState(null);
  const [carregando, setCarregando] = useState(false);

  async function escolherImagem() {
    const escolha = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 1 });
    if (!escolha.canceled) {
      setImagem(escolha.assets[0].uri);
      setResultado(null);
      setErro(null);
    }
  }

  async function analisar() {
    setCarregando(true);
    setErro(null);
    try {
      setResultado(await classificar(imagem, servidor));
    } catch (e) {
      setResultado(null);
      setErro(e.message);
    } finally {
      setCarregando(false);
    }
  }

  const positivo = resultado?.classe === 'Cardiomegalia';

  return (
    <SafeAreaView style={estilos.tela}>
      <StatusBar style="dark" />
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={{ flex: 1 }}>
        <ScrollView contentContainerStyle={estilos.conteudo}>
          <Text style={estilos.titulo}>CardioIA</Text>
          <Text style={estilos.subtitulo}>Raio-X de tórax: há sinais de cardiomegalia?</Text>

          <Text style={estilos.rotulo}>Servidor</Text>
          <TextInput style={estilos.campo} value={servidor} onChangeText={setServidor}
            autoCapitalize="none" autoCorrect={false} keyboardType="url" />

          <Pressable style={[estilos.botao, estilos.botaoSecundario]} onPress={escolherImagem}>
            <Text style={[estilos.textoBotao, { color: COR.primaria }]}>{imagem ? 'Trocar imagem' : 'Escolher raio-X'}</Text>
          </Pressable>

          {imagem && <Image source={{ uri: imagem }} style={estilos.previa} resizeMode="contain" />}

          <Pressable style={[estilos.botao, (!imagem || carregando) && estilos.desabilitado]}
            onPress={analisar} disabled={!imagem || carregando}>
            {carregando ? <ActivityIndicator color="#fff" /> : <Text style={estilos.textoBotao}>Analisar</Text>}
          </Pressable>

          {erro && <Text style={estilos.erro}>{erro}</Text>}

          {resultado && (
            <View style={[estilos.cartao, { borderLeftColor: positivo ? COR.positivo : COR.negativo }]}>
              <Text style={[estilos.classe, { color: positivo ? COR.positivo : COR.negativo }]}>{resultado.classe}</Text>
              <Text style={estilos.texto}>Probabilidade de cardiomegalia: <Text style={{ fontWeight: '700' }}>{Math.round(resultado.probabilidade * 100)}%</Text></Text>
              <View style={estilos.barra}><View style={[estilos.preenchido, { width: `${Math.round(resultado.probabilidade * 100)}%` }]} /></View>
              <Text style={estilos.detalhe}>Limiar {Math.round(resultado.limiar * 100)}% · modelo {resultado.modelo}</Text>
              <Text style={estilos.aviso}>{resultado.aviso}</Text>
            </View>
          )}
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const estilos = StyleSheet.create({
  tela: { flex: 1, backgroundColor: COR.fundo },
  conteudo: { padding: 20, gap: 12 },
  titulo: { fontSize: 28, fontWeight: '700', color: COR.primaria },
  subtitulo: { fontSize: 16, color: COR.suave, marginBottom: 8 },
  rotulo: { fontSize: 13, color: COR.suave },
  campo: { backgroundColor: '#fff', borderWidth: 1, borderColor: COR.borda, borderRadius: 8, padding: 10, fontSize: 15 },
  botao: { backgroundColor: COR.primaria, borderRadius: 10, padding: 14, alignItems: 'center' },
  botaoSecundario: { backgroundColor: '#fff', borderWidth: 1, borderColor: COR.primaria },
  desabilitado: { opacity: 0.4 },
  textoBotao: { color: '#fff', fontSize: 16, fontWeight: '600' },
  previa: { width: '100%', height: 260, backgroundColor: '#000', borderRadius: 10 },
  erro: { backgroundColor: '#fdecea', color: '#8a1f11', padding: 12, borderRadius: 8 },
  cartao: { backgroundColor: '#fff', borderRadius: 10, padding: 16, borderLeftWidth: 6, gap: 6 },
  classe: { fontSize: 22, fontWeight: '700' },
  texto: { fontSize: 15, color: COR.texto },
  barra: { height: 10, backgroundColor: COR.borda, borderRadius: 5, overflow: 'hidden' },
  preenchido: { height: '100%', backgroundColor: COR.primaria },
  detalhe: { fontSize: 13, color: COR.suave },
  aviso: { fontSize: 12, color: COR.suave, marginTop: 4 },
});
