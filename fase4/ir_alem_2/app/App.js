import { useState } from 'react';
import { StatusBar } from 'expo-status-bar';
import * as ImagePicker from 'expo-image-picker';
import {
  ActivityIndicator, Image, KeyboardAvoidingView, Platform, Pressable,
  ScrollView, StyleSheet, Text, TextInput, View,
} from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';

import { classificar } from './src/api';

// Endereço do Flask (fase4/parte2/app/app.py, porta 5050):
//   - navegador e simulador do iPhone: localhost é o próprio computador;
//   - emulador Android: o computador é 10.0.2.2;
//   - celular de verdade (Expo Go): troque pelo IP do computador na rede, ex.: http://192.168.0.10:5050.
export const SERVIDOR_PADRAO = Platform.OS === 'android' ? 'http://10.0.2.2:5050' : 'http://localhost:5050';

const COR = { primaria: '#b03a48', positivo: '#c0392b', negativo: '#1e8449', texto: '#1c2430', suave: '#5b6675', borda: '#d9dee6', fundo: '#f5f7fa' };

const EXPLICACAO = {
  Cardiomegalia: 'A rede encontrou sinais de coração aumentado nesta radiografia.',
  Normal: 'A rede não encontrou sinais de coração aumentado nesta radiografia.',
};

export default function App() {
  return (
    <SafeAreaProvider>
      <TelaPrincipal />
    </SafeAreaProvider>
  );
}

function TelaPrincipal() {
  const [servidor, setServidor] = useState(SERVIDOR_PADRAO);
  const [imagem, setImagem] = useState(null);
  const [resultado, setResultado] = useState(null);
  const [erro, setErro] = useState(null);
  const [carregando, setCarregando] = useState(false);

  async function escolherImagem() {
    const escolha = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 1 });
    if (!escolha.canceled) {
      setImagem(escolha.assets[0]);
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
  const corClasse = positivo ? COR.positivo : COR.negativo;
  const pct = resultado ? Math.round(resultado.probabilidade * 100) : 0;

  return (
    <SafeAreaView style={estilos.tela}>
      <StatusBar style="dark" />
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={{ flex: 1 }}>
        <ScrollView contentContainerStyle={estilos.conteudo}>
          <Text style={estilos.titulo}>♥ CardioIA</Text>
          <Text style={estilos.subtitulo}>Raio-X de tórax: há sinais de cardiomegalia?</Text>

          <Text style={estilos.rotulo}>Servidor</Text>
          <TextInput style={estilos.campo} value={servidor} onChangeText={setServidor}
            accessibilityLabel="Endereço do servidor"
            autoCapitalize="none" autoCorrect={false} keyboardType="url" />

          <Pressable style={[estilos.botao, estilos.botaoSecundario]} onPress={escolherImagem} accessibilityRole="button">
            <Text style={[estilos.textoBotao, { color: COR.primaria }]}>{imagem ? 'Trocar raio-X' : 'Escolher raio-X'}</Text>
          </Pressable>

          {imagem && (
            <Image source={{ uri: imagem.uri }} style={estilos.previa} resizeMode="contain"
              accessibilityLabel="Raio-X escolhido" />
          )}

          <Pressable style={[estilos.botao, (!imagem || carregando) && estilos.desabilitado]}
            onPress={analisar} disabled={!imagem || carregando} accessibilityRole="button"
            accessibilityState={{ disabled: !imagem || carregando }}>
            {carregando ? <ActivityIndicator color="#fff" /> : <Text style={estilos.textoBotao}>Analisar</Text>}
          </Pressable>

          {erro && <Text style={estilos.erro} accessibilityRole="alert">{erro}</Text>}

          {resultado && (
            <View style={[estilos.cartao, { borderLeftColor: corClasse }]} testID="resultado">
              <Text style={estilos.rotulo}>Categoria detectada</Text>
              <Text style={[estilos.classe, { color: corClasse }]}>{resultado.classe}</Text>
              <Text style={estilos.texto}>{EXPLICACAO[resultado.classe]}</Text>
              <Text style={estilos.texto}>
                Probabilidade de cardiomegalia: <Text style={{ fontWeight: '700' }}>{pct}%</Text>
              </Text>
              <View style={estilos.barra}>
                <View style={[estilos.preenchido, { width: `${pct}%`, backgroundColor: corClasse }]} />
                <View style={[estilos.marcaLimiar, { left: `${Math.round(resultado.limiar * 100)}%` }]} />
              </View>
              <Text style={estilos.detalhe}>
                Acima de {Math.round(resultado.limiar * 100)}% (limiar) o resultado é Cardiomegalia · modelo {resultado.modelo}
              </Text>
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
  conteudo: { padding: 20, gap: 12, width: '100%', maxWidth: 480, alignSelf: 'center' },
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
  classe: { fontSize: 26, fontWeight: '700' },
  texto: { fontSize: 15, color: COR.texto },
  barra: { height: 10, backgroundColor: COR.borda, borderRadius: 5, overflow: 'hidden', marginTop: 4 },
  preenchido: { height: '100%' },
  marcaLimiar: { position: 'absolute', top: 0, bottom: 0, width: 2, backgroundColor: COR.texto },
  detalhe: { fontSize: 13, color: COR.suave },
  aviso: { fontSize: 12, color: COR.suave, marginTop: 4 },
});
