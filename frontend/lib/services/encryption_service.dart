# frontend/lib/services/encryption_service.dart
import 'package:encrypt/encrypt.dart' as encrypt;
import 'package:pointycastle/export.dart';
import 'dart:convert';
import 'dart:typed_data';

class EncryptionService {
  late RSAPublicKey _publicKey;
  late RSAPrivateKey _privateKey;

  /// Generate RSA 2048-bit key pair
  Future<Map<String, String>> generateKeyPair() async {
    // Generate key pair
    final helper = RSAKeyHelper();
    final keyPair = helper.generateKeyPair();
    
    _publicKey = keyPair.publicKey as RSAPublicKey;
    _privateKey = keyPair.privateKey as RSAPrivateKey;

    // Export keys to PEM format
    final publicKeyPem = _rsaPublicKeyToPem(_publicKey);
    final privateKeyPem = _rsaPrivateKeyToPem(_privateKey);

    return {
      'public_key': publicKeyPem,
      'private_key': privateKeyPem,
    };
  }

  /// Encrypt message with recipient's public key
  String encryptMessage(String plainText, String recipientPublicKeyPem) {
    try {
      // Parse recipient's public key
      final recipientPublicKey = _pemToRSAPublicKey(recipientPublicKeyPem);

      // Generate random AES key
      final key = encrypt.Key.fromSecureRandom(32); // 256-bit
      final iv = encrypt.IV.fromSecureRandom(16);

      // Encrypt message with AES
      final encrypter = encrypt.Encrypter(encrypt.AES(key));
      final encrypted = encrypter.encrypt(plainText, iv: iv);

      // Encrypt AES key with RSA (recipient's public key)
      final rsaEncrypter = encrypt.Encrypter(
        encrypt.RSA(publicKey: recipientPublicKey),
      );
      final encryptedKey = rsaEncrypter.encrypt(base64.encode(key.bytes));

      // Combine: IV + encrypted key + encrypted message
      final combined = {
        'iv': base64.encode(iv.bytes),
        'key': encryptedKey.base64,
        'data': encrypted.base64,
      };

      return base64.encode(utf8.encode(jsonEncode(combined)));
    } catch (e) {
      print('Encryption error: $e');
      rethrow;
    }
  }

  /// Decrypt message with own private key
  String decryptMessage(String encryptedText) {
    try {
      // Decode from base64
      final combined = jsonDecode(utf8.decode(base64.decode(encryptedText)));

      // Extract components
      final iv = encrypt.IV(base64.decode(combined['iv']));
      final encryptedKeyBase64 = combined['key'];
      final encryptedDataBase64 = combined['data'];

      // Decrypt AES key with RSA private key
      final rsaDecrypter = encrypt.Encrypter(encrypt.RSA(privateKey: _privateKey));
      final decryptedKeyBase64 = rsaDecrypter.decrypt64(encryptedKeyBase64);
      final key = encrypt.Key(base64.decode(decryptedKeyBase64));

      // Decrypt message with AES key
      final encrypter = encrypt.Encrypter(encrypt.AES(key));
      final decrypted = encrypter.decrypt64(encryptedDataBase64, iv: iv);

      return decrypted;
    } catch (e) {
      print('Decryption error: $e');
      rethrow;
    }
  }

  /// Convert RSA public key to PEM format
  String _rsaPublicKeyToPem(RSAPublicKey publicKey) {
    var algorithmIdentifier = AlgorithmIdentifier(
      algorithm: Identifier('1.2.840.113549.1.1.1'), // RSA OID
      parameters: DerNull(),
    );
    var publicKeyInfo = PublicKeyInfo(algorithmIdentifier, publicKey);
    var encoded = DerEncoder().convert(publicKeyInfo);
    var base64encoded = base64.encode(encoded);
    return "-----BEGIN PUBLIC KEY-----\r\n" +
        base64encoded.replaceAllMapped(RegExp(r'.{1,64}'), (match) => '${match.group(0)}\r\n') +
        "-----END PUBLIC KEY-----";
  }

  /// Convert RSA private key to PEM format
  String _rsaPrivateKeyToPem(RSAPrivateKey privateKey) {
    var version = DerInteger(BigInt.from(0));
    var algorithmIdentifier = AlgorithmIdentifier(
      algorithm: Identifier('1.2.840.113549.1.1.1'),
      parameters: DerNull(),
    );
    var privateKeyInfo = PrivateKeyInfo(
      version,
      algorithmIdentifier,
      DerOctetString(DerEncoder().convert(privateKey)),
    );
    var encoded = DerEncoder().convert(privateKeyInfo);
    var base64encoded = base64.encode(encoded);
    return "-----BEGIN PRIVATE KEY-----\r\n" +
        base64encoded.replaceAllMapped(RegExp(r'.{1,64}'), (match) => '${match.group(0)}\r\n') +
        "-----END PRIVATE KEY-----";
  }

  /// Parse PEM public key to RSAPublicKey
  RSAPublicKey _pemToRSAPublicKey(String pem) {
    var lines = pem.split('\n')
        .where((line) => line.isNotEmpty && !line.contains('BEGIN') && !line.contains('END'))
        .join();
    
    var decoded = base64.decode(lines);
    var publicKeyInfo = PublicKeyInfo.fromDerEncoded(decoded);
    return publicKeyInfo.publicKey as RSAPublicKey;
  }

  /// Load private key from PEM
  void loadPrivateKey(String pem) {
    try {
      var lines = pem.split('\n')
          .where((line) => line.isNotEmpty && !line.contains('BEGIN') && !line.contains('END'))
          .join();
      
      var decoded = base64.decode(lines);
      var privateKeyInfo = PrivateKeyInfo.fromDerEncoded(decoded);
      _privateKey = privateKeyInfo.privateKey as RSAPrivateKey;
    } catch (e) {
      print('Error loading private key: $e');
      rethrow;
    }
  }
}

class RSAKeyHelper {
  RSAAsymmetricKeyPair generateKeyPair() {
    final secureRandom = FortunaRandom()..seed(
        KeyParameter(Uint8List.fromList(List.generate(32, (i) => i))));
    
    var rsaKeyGenerator = RSAKeyGenerator()
      ..init(ParametersWithRandom(
        RSAKeyGeneratorParameters(BigInt.from(65537), 2048, 64),
        secureRandom,
      ));

    var pair = rsaKeyGenerator.generateKeyPair();

    var myPublic = pair.publicKey as RSAPublicKey;
    var myPrivate = pair.privateKey as RSAPrivateKey;

    return RSAAsymmetricKeyPair(myPublic, myPrivate);
  }
}

class RSAAsymmetricKeyPair {
  final RSAPublicKey publicKey;
  final RSAPrivateKey privateKey;
  RSAAsymmetricKeyPair(this.publicKey, this.privateKey);
}
