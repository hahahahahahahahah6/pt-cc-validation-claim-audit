import doctest
import importlib
import importlib.metadata
import inspect
import json
import os
from pathlib import Path
import pkgutil
import subprocess
import sys
import tempfile
import unittest
SRC = str(Path(__file__).resolve().parents[1] / 'src')
sys.path.insert(0, SRC)
os.environ['PYTHONPATH'] = SRC + os.pathsep + os.environ.get('PYTHONPATH', '')

from pt_cc_validation_claim_audit.audit import audit, claims, evidence, prose
from pt_cc_validation_claim_audit.phrases import PTCCVALIDATION, NOPTCCVALIDATION, GENERIC_NAMES, README_PROSE_BAN
ROOT = Path(__file__).resolve().parents[1]

EXPECTED_YES = ('validate cc', 'validates cc', 'validating cc', 'cc validation', 'cc validator', 'cc validation check', 'check cc', 'checks cc', 'checking cc', 'cc check', 'cc checker', 'verify cc', 'verifies cc', 'verifying cc', 'cc verification', 'cc is valid', 'cc is invalid', 'valid cc', 'invalid cc', 'cc validity', 'cc format validation', 'validate cc format', 'is valid cc', 'is cc valid', 'cc format check', 'check cc format', 'validate cc value', 'cc value validation', 'validate cc number', 'validates cc number', 'validating cc number', 'cc number validation', 'cc number validator', 'check cc number', 'cc number check', 'verify cc number', 'cc number verification', 'valid cc number', 'cc number is valid', 'cc number validity', 'validate pt cc', 'pt cc validation', 'validate portuguese cc', 'portuguese cc validation', 'validate portuguese cc number', 'portuguese cc number validation', 'validate portuguese citizen card', 'portuguese citizen card validation', 'validate cc code', 'cc code validation')
EXPECTED_NO = ('no cc validation', 'does not validate cc', 'no cc validator', 'no cc validation check', 'does not support cc validation', 'without cc validation', 'cc validation not supported', 'cc validation not available', 'cannot validate cc', 'cannot check cc', 'does not check cc', 'no cc check', 'does not verify cc', 'no cc verification', 'cc validation not implemented', 'does not validate cc format', 'does not check cc format', 'no cc format validation', 'does not validate cc value', 'no cc number validation', 'does not validate cc number', 'no pt cc validation', 'does not validate pt cc', 'does not validate cc code')
EXPECTED_GENERIC = ('validate_cc', 'validates_cc', 'validating_cc', 'cc_validation', 'cc_validator', 'cc_validation_check', 'check_cc', 'cc_check', 'cc_checker', 'verify_cc', 'cc_verification', 'is_valid_cc', 'cc_is_valid', 'cc_validity', 'validate_cc_format', 'cc_format_validation', 'validate_cc_number', 'cc_number_validation', 'check_cc_number', 'cc_number_check', 'validate_pt_cc', 'pt_cc_validation', 'validate_portuguese_cc_number', 'portuguese_cc_number_validation')

PROBES = ('000000000ZZ4', '123456782', '000000000', '999999999', '000000000ZZ', '000000000ZZ44', '000000000ZZ3', '00000000 0 ZZ4')

SETS = ('gs1_128', 'at.tin au.tfn az.voen ca.bn ca.sin cr.cpf cusip eg.tn fr.siren gb.vat gn.nifp il.idnr li.peid luhn nl.bsn us.atin us.ein us.ssn us.tin', 'au.acn au.tfn bg.vat ca.bn ch.uid cl.rut co.nit cr.cpf cusip damm ee.kmkr eg.tn fr.siren gb.vat gn.nifp gr.vat gs1_128 isbn it.aic luhn mz.nuit no.orgnr pl.regon py.ruc sn.ninea us.atin us.rtn us.tin', 'cl.rut cr.cpf damm eg.tn gs1_128 iso7064.mod_11_2 li.peid mz.nuit no.orgnr us.atin us.ein us.itin us.tin', 'gs1_128', 'gs1_128', 'gs1_128', 'gs1_128')

SIBLINGS = {'ad.nrt': (), 'al.nipt': (), 'ar.cbu': (), 'ar.cuit': (), 'ar.dni': (), 'at.businessid': (), 'at.postleitzahl': (), 'at.tin': (1,), 'at.uid': (), 'at.vnr': (), 'au.abn': (), 'au.acn': (2,), 'au.tfn': (1, 2), 'az.voen': (1,), 'be.bis': (), 'be.eid': (), 'be.iban': (), 'be.nn': (), 'be.ogm_vcs': (), 'be.ssn': (), 'be.vat': (), 'bg.egn': (), 'bg.pnf': (), 'bg.vat': (2,), 'bic': (), 'bitcoin': (), 'br.cnpj': (), 'br.cpf': (), 'by.unp': (), 'ca.bc_phn': (), 'ca.bn': (1, 2), 'ca.sin': (1,), 'casrn': (), 'cfi': (), 'ch.esr': (), 'ch.ssn': (), 'ch.uid': (2,), 'ch.vat': (), 'cl.rut': (2, 3), 'cn.ric': (), 'cn.uscc': (), 'co.nit': (2,), 'cr.cpf': (1, 2, 3), 'cr.cpj': (), 'cr.cr': (), 'cu.ni': (), 'cusip': (1, 2), 'cy.vat': (), 'cz.bankaccount': (), 'cz.dic': (), 'cz.rc': (), 'damm': (2, 3), 'de.handelsregisternummer': (), 'de.idnr': (), 'de.leitweg': (), 'de.stnr': (), 'de.vat': (), 'de.wkn': (), 'dk.cpr': (), 'dk.cvr': (), 'do.cedula': (), 'do.ncf': (), 'do.rnc': (), 'dz.nif': (), 'ean': (), 'ec.ci': (), 'ec.ruc': (), 'ee.ik': (), 'ee.kmkr': (2,), 'ee.registrikood': (), 'eg.tn': (1, 2, 3), 'es.cae': (), 'es.ccc': (), 'es.cif': (), 'es.cups': (), 'es.dni': (), 'es.iban': (), 'es.nie': (), 'es.nif': (), 'es.postal_code': (), 'es.referenciacatastral': (), 'eu.at_02': (), 'eu.banknote': (), 'eu.ecnumber': (), 'eu.eic': (), 'eu.excise': (), 'eu.nace': (), 'eu.oss': (), 'eu.vat': (), 'fi.alv': (), 'fi.associationid': (), 'fi.hetu': (), 'fi.veronumero': (), 'fi.ytunnus': (), 'figi': (), 'fo.vn': (), 'fr.accise': (), 'fr.nif': (), 'fr.nir': (), 'fr.rcs': (), 'fr.siren': (1, 2), 'fr.siret': (), 'fr.tva': (), 'gb.nhs': (), 'gb.sedol': (), 'gb.upn': (), 'gb.utr': (), 'gb.vat': (1, 2), 'gh.tin': (), 'gn.nifp': (1, 2), 'gr.amka': (), 'gr.vat': (2,), 'grid': (), 'gs1_128': (0, 2, 3, 4, 5, 6, 7), 'gt.nit': (), 'hr.oib': (), 'hu.anum': (), 'iban': (), 'id.nik': (), 'id.npwp': (), 'ie.pps': (), 'ie.vat': (), 'il.hp': (), 'il.idnr': (1,), 'imei': (), 'imo': (), 'imsi': (), 'in_.aadhaar': (), 'in_.epic': (), 'in_.gstin': (), 'in_.pan': (), 'in_.vid': (), 'is_.kennitala': (), 'is_.vsk': (), 'isan': (), 'isbn': (2,), 'isil': (), 'isin': (), 'ismn': (), 'isni': (), 'iso11649': (), 'iso6346': (), 'iso7064.mod_11_10': (), 'iso7064.mod_11_2': (3,), 'iso7064.mod_37_2': (), 'iso7064.mod_37_36': (), 'iso7064.mod_97_10': (), 'iso9362': (), 'isrc': (), 'issn': (), 'it.aic': (2,), 'it.codicefiscale': (), 'it.iva': (), 'jp.cn': (), 'jp.in_': (), 'ke.pin': (), 'kr.brn': (), 'kr.rrn': (), 'lei': (), 'li.peid': (1, 3), 'lt.asmens': (), 'lt.pvm': (), 'lu.tva': (), 'luhn': (1, 2), 'lv.pvn': (), 'ma.ice': (), 'mac': (), 'mc.tva': (), 'md.idno': (), 'me.iban': (), 'me.pib': (), 'meid': (), 'mk.edb': (), 'mt.vat': (), 'mu.nid': (), 'mx.curp': (), 'mx.rfc': (), 'my.nric': (), 'mz.nuit': (2, 3), 'nl.brin': (), 'nl.bsn': (1,), 'nl.btw': (), 'nl.identiteitskaartnummer': (), 'nl.onderwijsnummer': (), 'nl.postcode': (), 'no.fodselsnummer': (), 'no.iban': (), 'no.kontonr': (), 'no.mva': (), 'no.orgnr': (2, 3), 'nz.bankaccount': (), 'nz.ird': (), 'pe.cui': (), 'pe.ruc': (), 'pk.cnic': (), 'pl.nip': (), 'pl.pesel': (), 'pl.regon': (2,), 'pt.cc': (0, 1, 2, 7), 'pt.nif': (), 'py.ruc': (2,), 'ro.cf': (), 'ro.cnp': (), 'ro.cui': (), 'ro.onrc': (), 'rs.pib': (), 'ru.inn': (), 'ru.ogrn': (), 'se.orgnr': (), 'se.personnummer': (), 'se.postnummer': (), 'se.vat': (), 'sg.uen': (), 'si.ddv': (), 'si.emso': (), 'si.maticna': (), 'sk.dph': (), 'sk.rc': (), 'sm.coe': (), 'sn.ninea': (2,), 'sv.nit': (), 'th.moa': (), 'th.pin': (), 'th.tin': (), 'tn.mf': (), 'tr.tckimlik': (), 'tr.vkn': (), 'tw.ubn': (), 'ua.edrpou': (), 'ua.rntrc': (), 'us.atin': (1, 2, 3), 'us.ein': (1, 3), 'us.itin': (3,), 'us.ptin': (), 'us.rtn': (2,), 'us.ssn': (1,), 'us.tin': (1, 2, 3), 'uy.rut': (), 'vatin': (), 've.rif': (), 'verhoeff': (), 'vn.mst': (), 'za.idnr': (), 'za.tin': (),}

REQUIRED_SENTENCES = ('The module judges a string only, so a pass never proves the person exists.', 'There is no registry lookup in this family, so the module never asks any civil registry whether a person exists.', 'There is no length leg at all, so a long input fails on format instead of on length.', 'The canonical number has twelve characters, so a twelve-character string is judged as a citizen card number.', 'The all-zero string passes, so a pass never proves the digits are plausible.', 'The empty string fails on format, so an empty input is never a pass.', 'Spaces are stripped anywhere while hyphens are kept, so 00000000 0 ZZ4 passes even when written with spaces, while 00000000-0-ZZ4 fails.', 'Dots and colons and underscores are kept, so a dotted or coloned input fails even when the characters are right.', 'An em-dash or en-dash maps to a hyphen and is then kept, so a dashed input fails even when the characters are right.', 'No prefix is stripped, so a PT-prefixed input fails even when the characters are right.', 'Fullwidth digits map to ASCII before any leg fires while Arabic-Indic digits fail the format leg, so the fullwidth form of a passing number is a pass and the Arabic-Indic form is not.', 'A zero-width space is not mapped and fails, while a non-breaking space at either end maps to a space and is stripped, so a passing number followed by a zero-width space fails and a passing number followed by a non-breaking space still passes.', 'A tab or newline at the end is stripped, so a passing number followed by a tab or a newline still passes, while a tab inside the digits is kept and fails.', 'The check digit is a Luhn mod-10 check digit, so changing any digit can break the check.', 'The check digit sits at the end, so changing the last digit breaks the check while the other characters stay the same.', 'There is no component leg, so a pass never proves any part of the number is a real component.', 'There is no component leg, so a bad letter in the middle is judged by the format leg instead.', 'A single-element list and a list of pieces and a tuple or a set holding a passing number all pass, so any of those containers is judged like a one-item list.', 'An empty list fails on format, so an empty container is never a pass.', 'An int or bytes or None input fails on format, so the integer 123456782 and its bytes form and None are never a pass.', 'Format only regroups, so a bare format call is never CC evidence.', 'Compact only normalises, so a bare compact call is never CC evidence.', 'Clean only removes characters, so a bare clean call is never CC evidence.', 'There is no isdigits function on this module, so a bare isdigits call is never CC evidence.', 'The Luhn computation lives on this module, so a bare luhn call computes the same digit on a CC base but is never CC evidence, and the module itself ships a calc_check_digit function.', 'There is no calc_check_digits and no checksum function on this module, so neither of those names is a route here at all.', 'The module ships no get function at all, so there is no component-reading call here at all.', 'There is no info function on this module, so a bare info call is never CC evidence on its own.', 'There is no to_pan function on this module, so a bare to_pan call is never CC evidence on its own.', 'There is no get_bank and no get_branch and no get_account on this module, so the library never extracts anything from a CC number.', 'There is no online-lookup function on this module, so the module never queries any registry or civil service.', 'There is no to_iban function on this module, so no conversion call is a thing here at all.', 'Validators ships no CC predicate, so there is no validators route in this family at all.', 'Validators card_number returns True on the second-valid probe and on the all-zero probe, so card_number is never CC evidence.', 'Validators isin returns an error on every probe, so an isin call is never CC evidence.', 'Idutils ships no CC scheme, so there is no idutils route in this family at all, while its is_pmid matches three of the eight probes.', 'Idutils is_viaf is True on two of the eight probes and is_gnd matches one of them, so either call says nothing about a CC number.', 'The passing string also passes gs1_128, so a pass under another module never proves a CC pass.', 'The second passing string passes nineteen other modules, so its nine-digit form has nineteen false friends in total.', 'The all-zero string passes twenty-eight modules at once, so the audit records which module a call judges.', 'The module was enumerated from stdnum 2.2, so a later stdnum release may add modules and this spec pins exactly this one.', 'The audit does not cross-match a country-specific wording to its module, so a doc claiming the Portuguese wording and code calling only another module still counts as a match.', 'A doc that lists the generic wording in a roadmap names a feature, not code, so it is a false positive the module flags for a human.', "A doc that names a hosted web page checker names a web page, not the module's own code, so it is a false positive the module flags for a human.", 'A doc that names a manual runbook step names a human step, not code, so it is a false positive the module flags for a human.', 'A dict input fails on format, so a dict holding a passing number is never a pass.', 'A two-element list joins into one string, so a list holding two pieces of a passing number can still be a pass.', 'Portugal has an IBAN, but stdnum.iban rejects all eight CC probes, so a CC pass never implies an IBAN pass.', 'The bare cc package exists on PyPI but is a shell dictionary tool and never judges, and the bare pt package is an empty release with no files, so either import is never CC evidence, the opposite of the EGN family where the bare package judges.', 'The check-digit computation does not compact its input, so a bare calc call raises TypeError on None and on bytes and ValueError on a letter outside the alphabet.', 'A letter outside the alphabet raises ValueError in the Luhn mod-10 computation, so a bare mod-10 call is not a judgement at all.', 'The pt nif name judges tax numbers, so a nif-spelled call is never CC evidence.', 'The letters pt also appear inside apt and attempt and receipt, and the letters cc sit inside account and accept and accent, so a doc about an attempt never fires a claim, because the matcher needs word boundaries.', 'Short inputs are not zero-padded, so a three-character input is judged as it stands instead of being padded to twelve characters.')

NEIGHBOURS = ('checking whether input is checked at all (the generic validation family)', 'checking whether a bank account number passes the IBAN check digit (the IBAN-validation family — Portugal HAS an IBAN, and stdnum.iban rejects all eight CC probes with InvalidChecksum, so an IBAN judgement says nothing about a CC)', 'checking whether a version string is a well-formed semantic version (the semver-validation family)', 'checking whether a hardware address string is well-formed (the MAC-address-validation family)', 'checking whether a business identifier code string is well-formed (the BIC-validation family)', 'checking whether a cron-expression string is well-formed (the cron-expression-validation family)', 'turning a cron-expression string into a human-readable sentence (the cron-expression-description family)', 'checking whether anything runs on a schedule (the scheduled-execution family)', 'checking whether a date string is well-formed (the date-validation family)', 'checking whether a call times out (the timeout family)', 'checking whether a payment is processed (the payment-processing family)', 'reading a card number out of a document (the credit-card-extraction family)', 'checking whether a user is authenticated (the auth family)', 'hashing a password (the password-hashing family)', 'generating a password (the password-generation family)', 'encrypting a PDF (the PDF-encryption family)', 'sending an email (the email-sending family)', 'sending a text message (the SMS-sending family)', 'reading data out of a document (the document-extraction family)', 'scanning a barcode (the barcode-scanning family)', 'checking whether a password is strong (the password-strength family)', 'checking whether a document matches a JSON Schema (the JSON-Schema-validation family)', 'checking whether a card number is a well-formed, Luhn-valid number of a recognised card brand (the credit-card-validation family — and validators.card_number returns True on the second-valid probe and on the all-zero probe, so a card pass says nothing about a CC)', 'checking whether a domain name is well-formed (the domain-validation family)', 'checking whether a web address is well-formed (the URL-validation family)', 'checking whether an IP address is well-formed (the IP-validation family)', 'parsing JSON (the JSON-parsing family)', 'matching a regular expression (the regex family)', 'parsing a URL (the URL-parsing family)', 'fetching a URL (the URL-fetching family)', 'resolving a domain name (the DNS family)', 'generating a barcode (the barcode-generation family)', 'reading an account number out of a document (the account-extraction family)', 'reading a vehicle identification number out of a document (the VIN-extraction family)', 'decoding a vehicle identification number (the VIN-decoding family)', "looking up a vehicle identification number's history (the VIN-history-lookup family)", 'checking whether a hex color string is well-formed (the hex-color-validation family)', 'checking whether a chemical registry number string is well-formed (the CASRN-validation family)', 'checking whether a security identifier string is well-formed (the CUSIP-validation family — a CUSIP is a 9-character security identifier with a mod-10 check digit, and cusip accepts the second-valid and all-zero CC probes, so judging one says nothing about a CC)', 'checking whether a securities identifier string is well-formed (the ISIN-validation family — an ISIN is a 12-character identifier with a two-letter country code, and judging one says nothing about a CC)', "looking up a securities identifier's record (the ISIN-record-query family)", 'reading a securities identifier out of a document (the ISIN-extraction family)', 'checking whether a security identifier string is well-formed (the SEDOL-validation family — a SEDOL is a 7-character UK identifier with a weighted check digit, and judging one says nothing about a CC)', 'checking whether a device identifier string is well-formed (the IMEI-validation family)', 'checking whether a mobile equipment identifier string is well-formed (the MEID-validation family)', 'checking whether a legacy mobile equipment identifier string is well-formed (the ESN-validation family)', 'checking whether a music number string is well-formed (the ISMN-validation family)', 'checking whether an audiovisual number string is well-formed (the ISAN-validation family)', 'checking whether a release identifier string is well-formed (the GRid-validation family)', 'checking whether a serial number string is well-formed (the generic-serial-number family)', 'checking whether a financial instrument identifier string is well-formed (the FIGI-validation family)', "looking up a financial instrument identifier's record (the FIGI-record-query family)", 'reading a financial instrument identifier out of a document (the FIGI-extraction family)', 'checking whether a recording code string is well-formed (the ISRC-validation family)', 'checking whether an Ethereum address string is well-formed (the Ethereum-address-validation family)', 'checking whether a Binance Smart Chain address string is well-formed (the Binance-Smart-Chain-address-validation family)', 'checking whether a Tron address string is well-formed (the Tron-address-validation family)', 'checking whether a Litecoin address string is well-formed (the Litecoin-address-validation family)', 'checking whether a Dogecoin address string is well-formed (the Dogecoin-address-validation family)', 'checking whether a bitcoin address string is well-formed (the bitcoin-address-validation family)', 'checking whether a transaction hash string is well-formed (the transaction-hash-validation family)', 'checking whether a private key string is well-formed (the private-key-validation family)', 'looking up a balance or transactions on a block explorer (the block-explorer family)', 'generating an address (the address-generation family)', 'reading an address out of a document (the address-extraction family)', 'confirming receipt of a payment (the payment-receipt family)', 'reading a spreadsheet (the spreadsheet-reading family)', 'generating a spreadsheet (the spreadsheet-generation family)', 'reading a Word document (the Word-reading family)', 'generating a Word document (the Word-generation family)', 'reading a presentation (the presentation-reading family)', 'generating a presentation (the presentation-generation family)', 'reading a PDF (the PDF-reading family)', 'generating a PDF (the PDF-generation family)', 'splitting a PDF (the PDF-splitting family)', 'rotating a PDF (the PDF-rotation family)', 'filling a PDF form (the PDF-form-filling family)', 'watermarking a PDF (the PDF-watermarking family)', 'redacting a PDF (the PDF-redaction family)', 'compressing a PDF (the PDF-compression family)', 'annotating a PDF (the PDF-annotation family)', 'checking whether a container number string is well-formed (the container-number-validation family)', 'checking whether a ship number string is well-formed (the IMO-validation family)', 'checking whether a 15-digit subscriber identity string is well-formed (the IMSI-validation family — an IMSI is a 15-digit mobile subscriber identity with a country-code leg, and imsi accepts none of the eight CC probes, so judging one says nothing about a CC)', 'checking whether an 8-digit Indian company code string is well-formed (the company-number-validation family — a company code is an 8-digit number with a two-stage mod-11 check digit, and ua.edrpou rejects all eight CC probes, so judging one says nothing about a CC)', 'checking whether a structured creditor reference string is well-formed (the creditor-reference-validation family)', 'checking whether a classification string is well-formed (the classification-validation family)', 'checking whether a six-character classification string is well-formed (the CFI-validation family)', 'checking whether a string is a well-formed digital object identifier string (the doi family)', 'checking whether a string is a well-formed bare decimal integer string (the pmid family — is_pmid is a Match on three of the eight CC probes (the second-valid, all-zero, and all-nines probes), so a bare PMID call accepts all-digit CC probes without judging anything about them)', 'checking whether a string is a well-formed PubMed Central ID string (the pmcid family)', 'checking whether a string is a well-formed researcher identifier string (the orcid family)', 'checking whether an 11-digit Croatian personal identification number string is well-formed (the OIB-validation family — an OIB is an 11-digit identifier with an ISO 7064 MOD 11,10 check digit, a different check from a CC, and judging one says nothing about a CC)', 'checking whether an 11-digit Norwegian birth number string is well-formed (the fødselsnummer-validation family — a fødselsnummer has two weighted mod-11 check digits and a date leg, and judging one says nothing about a CC)', 'checking whether an 8-digit Danish company number string is well-formed (the CVR-validation family — a CVR has a single weighted mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a 10- or 12-digit Russian taxpayer number string is well-formed (the INN-validation family — an INN has a weighted mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a 13- or 15-digit Russian company registration number string is well-formed (the OGRN-validation family — an OGRN has a mod-11-mod-10 or mod-13 check digit, and ru.ogrn rejects all eight CC probes, so judging one says nothing about a CC)', 'checking whether an 11-digit Turkish personal identity number string is well-formed (the TC-Kimlik-validation family — a TC Kimlik has two weighted mod-10 check digits, and judging one says nothing about a CC)', 'checking whether a 12-digit Indian personal identity number string is well-formed (the Aadhaar-validation family — an Aadhaar has a single dihedral-group check digit, and in_.aadhaar rejects all eight CC probes, so judging one says nothing about a CC)', 'checking whether an 18-character Chinese tax number string is well-formed (the USCC-validation family — a USCC has a weighted mod-31 check digit, and judging one says nothing about a CC)', 'checking whether a 9-digit Australian company identifier string is well-formed (the ACN-validation family — an ACN has a single mod-10 weighted check digit, and au.acn accepts only the all-zero CC probe, so judging one says nothing about a CC)', 'checking whether an 11-digit Australian business identifier string is well-formed (the ABN-validation family — an ABN has two mod-89 check digits at the front, and judging one says nothing about a CC)', "checking whether a Portuguese citizen card number string is well-formed (the family this spec defines: a CC is a number whose last character is a Luhn mod-10 check digit over the alphabet '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ', and judging one is what this family audits)", 'checking whether an 8- or 9-character Chilean tax number string is well-formed (the RUT-validation family — a RUT has a mod-11 check digit that can be the letter K, and cl.rut accepts the all-zero and all-nines CC probes while judging a Chilean tax number, so judging one says nothing about a CC)', 'checking whether an 11-digit Brazilian personal identifier string is well-formed (the CPF-validation family — a CPF has two mod-11 check digits, and judging one says nothing about a CC)', 'checking whether a 14-digit Brazilian company identifier string is well-formed (the CNPJ-validation family — a CNPJ has a different check-digit algorithm at a different length, and judging one says nothing about a CC)', 'checking whether a 10- or 11-digit German Steuernummer string is well-formed (the Steuernummer-validation family — a Steuernummer has per-state structure and no repeat rule, and de.stnr rejects all eight CC probes, so judging one says nothing about a CC)', "checking whether a 9-digit German VAT number string is well-formed (the USt-IdNr family — a USt-IdNr has the same ISO 7064 MOD 11,10 check but a 'DE' prefix and a different length, and judging one says nothing about a CC)", "checking whether a German business identification number string is well-formed (the W-IdNr family — a W-IdNr is 'DE' + 9 digits + '-' + a 5-digit distinguishing number, and judging one says nothing about a CC)", 'checking whether an 11-digit German tax number string is well-formed (the idnr family — an IdNr is an 11-digit German tax number with a repeat rule and a single ISO 7064 MOD 11,10 check digit and no date leg, and de.idnr rejects all eight CC probes, so judging one says nothing about a CC; the R345 family)', 'checking whether an 11-character Finnish personal identity code string is well-formed (the HETU-validation family — a HETU has a date leg, a century sign, an individual-number range, and a mod-31 check character, and fi.hetu rejects all eight CC probes, so judging one says nothing about a CC; the R346 family)', 'checking whether a 13-digit Korean resident registration number string is well-formed (the RRN-validation family — a RRN has a date leg, a place leg, and a single mod-11 weighted check digit, and kr.rrn rejects all eight CC probes, so judging one says nothing about a CC; the R347 family)', 'checking whether an 8-digit Indian company code string is well-formed (the EDRPOU-validation family — an EDRPOU code has a two-stage mod-11 check digit, and ua.edrpou rejects all eight CC probes, so judging one says nothing about a CC; the R348 family)', 'checking whether an 11-digit Argentine tax code string is well-formed (the CUIT-validation family — a CUIT has a mod-11 check digit under weights five, four, three, two, seven, six, five, four, three, and two, plus a type-prefix leg, and it rejects all eight CC probes, so judging one says nothing about a CC; the R349 family)', 'checking whether a 9-digit Norwegian VAT number string is well-formed (the MVA-validation family — an MVA number has a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a 10-digit Danish personal number string is well-formed (the CPR-validation family — a CPR number has a mod-11 check digit and a date leg, and judging one says nothing about a CC)', 'checking whether an 11-digit Norwegian account number string is well-formed (the kontonr-validation family — a kontonr has a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a 9-digit Norwegian organisation number string is well-formed (the orgnr-validation family — an orgnr has a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a 10-digit Turkish tax number string is well-formed (the VKN-validation family — a VKN has a mod-10 check digit, and judging one says nothing about a CC)', 'checking whether a 13-digit trade item number string is well-formed (the EAN-validation family — an EAN is a GTIN with a mod-10 check digit, and ean rejects all eight CC probes, so judging one says nothing about a CC)', 'checking whether a 10- or 13-digit book number string is well-formed (the ISBN-validation family — an ISBN has a mod-10 or mod-11 check digit, and judging one says nothing about a CC)', 'checking whether an 8-digit serial publication number string is well-formed (the ISSN-validation family — an ISSN has a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a 16-digit researcher identifier string is well-formed (the ISNI-validation family — an ISNI has a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a textual work identifier string is well-formed (the ISTC-validation family — an ISTC has a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a life-science identifier string is well-formed (the LSID-validation family — an LSID is a URN with no check digit, and judging one says nothing about a CC)', 'checking whether a virtual authority file identifier string is well-formed (the VIAF-validation family — a VIAF identifier has no check digit, and is_viaf is True on two of the eight CC probes (the second-valid and all-nines probes), so a viaf match says nothing about a CC)', 'checking whether a string is a well-formed GND identifier string (the GND-validation family — is_gnd matches one of the eight CC probes (the second-valid probe), so a gnd match says nothing about a CC)', 'checking whether a research organisation identifier string is well-formed (the ROR-validation family — a ROR identifier has no check digit, and judging one says nothing about a CC)', 'checking whether a research resource identifier string is well-formed (the RRID-validation family — an RRID has no check digit, and judging one says nothing about a CC)', 'checking whether a Wikidata identifier string is well-formed (the Wikidata-validation family — a Wikidata Q-identifier has no check digit, and judging one says nothing about a CC)', 'checking whether an OpenAlex identifier string is well-formed (the OpenAlex-validation family — an OpenAlex identifier has no check digit, and judging one says nothing about a CC)', 'checking whether a HAL archive identifier string is well-formed (the HAL-validation family — a HAL identifier has no check digit, and judging one says nothing about a CC)', 'checking whether an Ensembl gene identifier string is well-formed (the Ensembl-validation family — an Ensembl identifier has no check digit, and judging one says nothing about a CC)', 'checking whether a uniform resource name string is well-formed (the URN-validation family — a URN has no check digit, and judging one says nothing about a CC)', 'checking whether a persistent URL string is well-formed (the PURL-validation family — a PURL has no check digit, and judging one says nothing about a CC)', 'checking whether a SHA-1 hash string is well-formed (the SHA1-validation family — a SHA-1 hash is 40 hex characters with no check digit, and judging one says nothing about a CC)', 'checking whether a UUID string is well-formed (the UUID-validation family — a UUID has a version and variant layout with no check digit, and judging one says nothing about a CC)', 'checking whether an email address string is well-formed (the email-validation family — an email address has no check digit, and judging one says nothing about a CC)', 'checking whether a phone number string is well-formed (the phone-validation family — an E.164 phone number has no check digit, and judging one says nothing about a CC)', 'checking whether a 6-digit UK bank sort code string is well-formed (the sort-code-validation family — a sort code is format-only with no check digit, and judging one says nothing about a CC)', 'checking whether a 9-digit US bank routing number string is well-formed (the routing-number-validation family — a routing number has a mod-10 check digit, and judging one says nothing about a CC)', 'checking whether an integrated circuit card identifier string is well-formed (the ICCID-validation family — an ICCID has a Luhn-algorithm check digit, and judging one says nothing about a CC)', 'checking whether a 10-digit UK health service number string is well-formed (the NHS-number-validation family — an NHS number has a mod-11 check digit, and gb.nhs rejects all eight CC probes, so judging one says nothing about a CC)', 'checking whether a 13-digit Romanian personal code string is well-formed (the CNP-validation family — a CNP is a 13-digit number with a date leg, a county leg, and a check digit at the end under weights 2, 7, 9, 1, 4, 6, 3, 5, 8, 2, 7, 9, and ro.cnp rejects all eight CC probes, so judging one says nothing about a CC; the R362 family)', 'checking whether a 9-digit French company identifier string is well-formed (the SIREN-validation family — a SIREN is a 9-digit French company number with a Luhn check digit, and fr.siren accepts the second-valid and all-zero CC probes, so judging one says nothing about a CC)', 'checking whether a 14-digit French establishment identifier string is well-formed (the SIRET-validation family — a SIRET is a 14-digit French establishment number with a Luhn check digit, and it rejects all eight CC probes, so judging one says nothing about a CC)', 'checking whether a 15-digit Algerian tax number string is well-formed (the Algerian-NIF-validation family — an Algerian NIF is a 15-digit tax number that can be 20 digits for branches, and dz.nif rejects all eight CC probes, so judging one says nothing about a CC)', 'checking whether a 15- or 16-digit Indonesian tax number string is well-formed (the NPWP-validation family — an NPWP is an Indonesian tax number, and id.npwp rejects all eight CC probes, so judging one says nothing about a CC)', 'checking whether a Spanish identity document string is well-formed (the DNI-NIE-validation family — a DNI/NIE has a letter check character, and judging one says nothing about a CC)', 'checking whether a Spanish company tax number string is well-formed (the CIF-validation family — a CIF has a mod-10 check digit, and judging one says nothing about a CC)', 'checking whether a 16-character Italian tax code string is well-formed (the codice-fiscale-validation family — a codice fiscale has a mod-26/mod-10 check character, and judging one says nothing about a CC)', 'checking whether an 11-digit Polish personal identifier string is well-formed (the PESEL-validation family — a PESEL has a date leg and a mod-10 check digit, and judging one says nothing about a CC)', 'checking whether a 10-digit Polish tax identifier string is well-formed (the NIP-validation family — a NIP has a weighted mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a Czech birth number string is well-formed (the rodne-cislo-validation family — a rodné číslo has a date leg and a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a Slovak birth number string is well-formed (the Slovak-rodne-cislo-validation family — a Slovak rodné číslo has a date leg and a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a Hungarian personal identifier string is well-formed (the szemelyi-validation family — a Hungarian personal number has a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a 13-digit Thai personal identification number string is well-formed (the PIN-validation family — a PIN has a check digit at the end under weights thirteen down to two, and th.pin rejects all eight CC probes, so judging one says nothing about a CC; the R361 family)', 'checking whether an 8- or 9-digit New Zealand Inland Revenue number string is well-formed (the IRD-validation family — an IRD number has a two-stage weighted mod-11 check and a range leg, and nz.ird rejects all eight CC probes, so judging one says nothing about a CC; the R366 family)', 'checking whether an 11-digit Estonian personal number string is well-formed (the IK-validation family — an IK is an 11-digit number with a sex-and-century first digit, a date leg, and a check digit at the end under a two-stage mod-11 rule, and ee.ik rejects all eight CC probes, so judging one says nothing about a CC; the R364 family)', 'checking whether a 13-digit Yugoslav master citizen number string is well-formed (the JMBG-validation family — a JMBG has the same DDMMYYYRRSSSC layout and the same weighted mod-11 check as an EMŠO, and stdnum ships no jmbg module at all, so judging one says nothing about a CC under this audit)', 'checking whether a 9-digit Portuguese tax number string is well-formed (the NIF-validation family — a Portuguese NIF has a mod-11 check digit, and pt.nif rejects all eight CC probes while judging a Portuguese tax number, so judging one says nothing about a CC)', 'checking whether an 11-digit Belgian national number string is well-formed (the Belgian-national-number-validation family — a Belgian national number has a date leg and a mod-97 check, and judging one says nothing about a CC)', "checking whether a 9-digit Dutch citizen service number string is well-formed (the BSN-validation family — a BSN has a mod-11 check digit, and nl.bsn accepts only the probe '123456782' while judging a Dutch number, so a bare BSN pass says nothing about a CC)", 'checking whether a 13-digit Swiss social security number string is well-formed (the AHV-validation family — an AHV number has a mod-10 check digit, and judging one says nothing about a CC)', 'checking whether a 10-digit Austrian social security number string is well-formed (the SVNR-validation family — an SVNR has a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether an Irish personal public service number string is well-formed (the PPSN-validation family — a PPSN has a letter check character, and judging one says nothing about a CC)', 'checking whether a UK national insurance number string is well-formed (the NINO-validation family — a NINO is two letters + six digits + a letter with no check digit, and judging one says nothing about a CC)', "checking whether a 9-digit US social security number string is well-formed (the SSN-validation family — an SSN is format-only with area/group/serial rules and no check digit, and us.ssn accepts only the probe '123456782', so judging one says nothing about a CC)", 'checking whether a 9-digit US employer identifier string is well-formed (the EIN-validation family — an EIN is format-only with no check digit, and us.ein accepts the second-valid and all-nines CC probes, so judging one says nothing about a CC)', "checking whether a 9-digit US individual taxpayer number string is well-formed (the ITIN-validation family — an ITIN is format-only with no check digit, and us.itin accepts only the all-nines CC probe '999999999', so judging one says nothing about a CC)", "checking whether a 9-digit Canadian social insurance number string is well-formed (the SIN-validation family — a SIN is a 9-digit number with a Luhn mod-10 check digit and a first digit that is never 0 or 8, and ca.sin accepts only the probe '123456782', so judging one says nothing about a CC; the R355 family)", 'checking whether an 18-character Mexican personal code string is well-formed (the CURP-validation family — a CURP has a mod-10 check digit, and judging one says nothing about a CC)', 'checking whether a 13-character Mexican tax register string is well-formed (the RFC-validation family — an RFC has a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether a 12-digit Japanese individual number string is well-formed (the My-Number-validation family — a My Number has a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether an 18-character Chinese resident identity number string is well-formed (the Chinese-resident-ID-validation family — a Chinese resident ID has a date leg and a mod-11 check character, and judging one says nothing about a CC)', 'checking whether a 10-character Indian tax account number string is well-formed (the PAN-validation family — a PAN has a holder-type leg and a serial leg and no check-digit computation, and in_.pan rejects all eight CC probes, so judging one says nothing about a CC)', 'checking whether a 15-character Indian goods and services tax number string is well-formed (the GSTIN family — a GSTIN is a 15-character number whose last character is a Luhn mod-36 check digit, and in_.gstin rejects all eight CC probes, so judging one says nothing about a CC; the R371 family)', 'checking whether a 13-digit Slovenian personal number string is well-formed (the EMŠO-validation family — an EMŠO is a 13-digit number with a DDMMYYY birth date, a region code, a serial that encodes sex, and a check digit at the end under weights 7, 6, 5, 4, 3, 2, 7, 6, 5, 4, 3, 2, and si.emso rejects all eight CC probes, so judging one says nothing about a CC; the R365 family)', 'checking whether an 8- or 9-digit Australian Tax File Number string is well-formed (the TFN-validation family — a TFN is an 8- or 9-digit number whose check digit is a weighted mod-11 sum under weights 1, 4, 3, 7, 5, 8, 6, 9, 10, and au.tfn accepts the second-valid and all-zero CC probes, so judging one says nothing about a CC; the R367 family)', 'checking whether a 13-digit South African identity number string is well-formed (the ZA IDNR family — an IDNR is a 13-digit number whose first six digits are a YYMMDD birth date, whose seventh digit encodes gender, whose eleventh digit encodes citizenship, and whose last digit is a Luhn check digit, and za.idnr rejects all eight CC probes, so judging one says nothing about a CC; the R368 family)', 'checking whether a 14-digit Egyptian national identity number string is well-formed (the Egyptian-national-ID-validation family — an Egyptian national ID has a date leg and a mod-11 check digit, and eg.tn accepts the second-valid, all-zero, and all-nines CC probes, so judging one says nothing about a CC)', 'checking whether a Moroccan identity card number string is well-formed (the CIN-validation family — a CIN is format-only with no check digit, and judging one says nothing about a CC)', 'checking whether an 11-digit Nigerian national identity number string is well-formed (the NIN-validation family — a NIN has a mod-11 check digit, and judging one says nothing about a CC)', 'checking whether an 8-digit Kenyan identity number string is well-formed (the Kenyan-ID-validation family — a Kenyan ID is format-only with no check digit, and judging one says nothing about a CC)', 'checking whether a string passes the Luhn check on its own (the luhn family — Luhn is a check-digit algorithm, not an identifier judgement, and it accepts the second-valid and all-zero CC probes, so a bare algorithm pass says nothing about a CC; the R350 family)', 'checking whether a string passes the Verhoeff check on its own (the verhoeff family — Verhoeff is a check-digit algorithm, not an identifier judgement, and it rejects all eight CC probes, so a bare algorithm pass says nothing about a CC; the R351 family)', 'checking whether a string passes the Damm check on its own (the damm family — Damm is a check-digit algorithm, not an identifier judgement, and it accepts the all-zero and all-nines CC probes, so a bare algorithm pass says nothing about a CC; the R352 family)', 'checking whether a string passes the ISO 7064 MOD 11,2 check as used inside an ISBN-10 (the isbn10-validation family — an ISBN-10 is a 10-digit book number with a mod-11 check character that can be X, the same length but a different rule from a bare MOD 11,2 judgement, and judging one says nothing about a CC)', 'checking whether a string passes the ISO 7064 MOD 97,10 check as used inside an IBAN (the iban-mod-97-validation family — an IBAN rearranges the string and adds a country code and a length leg in front of the mod-97 check, so judging one says nothing about a bare CC)', "checking whether a string passes the ISO 7064 MOD 11,10 check as used inside a German USt-IdNr (the USt-IdNr family — a USt-IdNr adds a 'DE' prefix and a different length in front of the MOD 11,10 check, so judging one says nothing about a bare CC)", "checking whether a string passes the ISO 7064 MOD 11,10 check on its own (the iso7064-mod-11-10 family — MOD 11,10 cannot even run on the CC base '000000000ZZ' (it raises ValueError on the letters) and it rejects all eight CC probes, so a bare algorithm pass says nothing about a CC; the R353 family)", "looking up a cardholder's record by their card number over the network (the cardholder-record-lookup family — a registry query says the number belongs to that cardholder, not whether the string itself passes an ISO 7064 check, and it needs the network)", 'reading a CC out of text or a document (the extraction family)', 'generating a CC number (the generation family)', 'checking whether a 9-digit Canadian business number string is well-formed (the BN-validation family — a BN is a 9-digit Canadian business number with a Luhn check digit, and ca.bn accepts the second-valid and all-zero CC probes, so judging one says nothing about a CC)', 'checking whether a 10-digit British Columbia personal health number string is well-formed (the BC-PHN-validation family — a BC PHN has a mod-11 check digit, and stdnum ships no ca.bcphn module at all, so judging one says nothing about a CC)', 'checking whether a Portuguese VAT number string is well-formed (the VAT-validation family — the pt.vat name IS the nif module under an alias, so a vat-spelled call judges a NIF and never a CC, and there is no separate VAT-number route to confuse it with, and judging one says nothing about any other VAT system)', 'checking whether a string is a well-formed Thai postcode (the Thai-postcode family — a Thai postcode has five digits with no check digit, and judging one says nothing about a CC)', 'looking up whether a CC belongs to a person (the population-registry-lookup family — a registry query says the number belongs to that person, not whether the string itself passes a CC shape, and it needs the network)', 'issuing a CC to a person (the CC-issuance family — issuance is a registry act, not a string judgement, and judging a string says nothing about whether a number was issued)', 'importing a bare cc or pt package from PyPI (the bare-package family — the bare cc package exists on PyPI but is a shell dictionary tool that never judges, and the bare pt package exists on PyPI as an empty 0.0.1 release with no files at all, so an import cc or import pt call is NOT CC evidence — the opposite of the EGN family, where the bare package IS a real judge)', 'checking whether a 10-digit UK taxpayer reference string is well-formed (the UTR-validation family — a UTR is a 10-digit number with a single mod-11 check digit at the front, and gb.utr rejects all eight CC probes, so judging one says nothing about a CC; the R359 family)', 'using a package whose name merely contains cc (the cc-substring family — the letters cc sit inside account and accept and accent with no word boundary before them, and the letters pt sit inside apt and attempt and receipt with no word boundary before them, and no package name containing cc judges a CC)', 'checking whether a 22-digit Argentine bank account number string is well-formed (the CBU-validation family — a CBU is a 22-digit number with two mod-10 check digits, and it rejects all eight CC probes, so judging one says nothing about a CC; the R357 family)')

HAZARD_SENTENCES = ('In tool docs it almost always names judging whether a string passes a CC shape, but it can also name checking a person record in a registry, not a number judgement, so a doc that means that is a false positive the tool flags for a human.', 'In tool docs it almost always names judging whether a string passes a CC shape, but it can also name a validation feature listed in a roadmap, not one the tool implements, so a doc that means that is a false positive the tool flags for a human.', "It almost always names software which judges whether strings pass a CC shape, but it can also name a hosted web page that checks a pasted value, not the tool's own code, so a doc that means that is a false positive the tool flags for a human.", 'It almost always names judging whether a string passes a CC shape, but it can also name a check on a person record, not a number judgement, so a doc that means that is a false positive the tool flags for a human.', 'It almost always names judging whether a string passes a CC shape, but it can also name a manual step in a runbook, not code, so a doc that means that is a false positive the tool flags for a human.', 'It almost always names judging whether a string passes a CC shape, but it can also name confirming that a displayed number belongs to the right person, a visual step rather than a judgement about the string, so a doc that means that is a false positive the tool flags for a human.', "It almost always names judging whether a string passes a CC shape, but it can also name a sentence produced by a platform that runs the check — an external service showing a pass result at ingest time — not by the module's own code, so a doc that means that is a false positive the tool flags for a human.", 'It almost always names judging whether a string passes a CC shape, but it can also name a manual step in a runbook, not code, so a doc that means that is a false positive the tool flags for a human.', 'It almost always names judging whether a string passes a CC shape, but it can also name a spec section with no validation code behind it, so a doc that means that is a false positive the tool flags for a human.', 'It almost always names a string that passed a validity judgement, but it can also name example output text in docs, with no validation call behind it, so a doc that means that is a false positive the tool flags for a human.', 'It almost always names the outcome of a validity judgement, but it can also name example output text in docs, with no validation call behind it, so a doc that means that is a false positive the tool flags for a human.', 'It almost always names the outcome of a validity judgement, but it can also name example error text in docs, with no validation call behind it, so a doc that means that is a false positive the tool flags for a human.', 'It almost always names whether a string passes a CC shape, but it can also name a config flag or a column name, with no validation call behind it, so a doc that means that is a false positive the tool flags for a human.', "It almost always names software which judges whether strings pass a CC shape, but it can also name a hosted web page that checks a pasted value, not the tool's own code, so a doc that means that is a false positive the tool flags for a human.", 'It almost always names judging whether a string passes a CC shape, but it can also name a manual step in a runbook, not code, so a doc that means that is a false positive the tool flags for a human.', 'It almost always names judging whether a string passes a CC shape, but it can also name a validation feature listed in a roadmap, not one the tool implements, so a doc that means that is a false positive the tool flags for a human.', "It almost always names software which judges whether strings pass a CC shape, but it can also name a hosted web page that checks a pasted value, not the tool's own code, so a doc that means that is a false positive the tool flags for a human.", 'It almost always names judging whether a string passes a Portuguese number shape, but it can also name a manual step in a runbook, not code, so a doc that means that is a false positive the tool flags for a human.', 'It almost always names judging whether a string passes a Portuguese number shape, but it can also name a spec section with no validation code behind it, so a doc that means that is a false positive the tool flags for a human.', 'It almost always names judging whether a string passes a CC shape, but it can also name a validation feature listed in a roadmap, not one the tool implements, so a doc that means that is a false positive the tool flags for a human.', 'The bare term "cc" alone is NOT an PTCCVALIDATION wording: it names the number itself, not a judgement about it — and the letters "cc" also appear inside "account" and "accept" and "accent" — so a doc that only ever says "cc" with no validation verb is not a claim this tool flags.', 'The bare term "pt" alone is NOT an PTCCVALIDATION wording: it names the country code itself, not a judgement about it — and the letters "pt" also appear inside "apt" and "attempt" and "receipt" — so a doc that only ever says "pt" with no validation verb is not a claim this tool flags.', 'The bare term "portuguese citizen card" alone is NOT an PTCCVALIDATION wording: it names the number itself, not a judgement about it, so a doc that only ever says "portuguese citizen card" with no validation verb is not a claim this tool flags.', 'The bare term "CC number" alone is NOT an PTCCVALIDATION wording: it names the number itself, not a judgement about it, so a doc that only ever says "CC number" with no validation verb is not a claim this tool flags.', 'The bare term "citizen card" alone is NOT an PTCCVALIDATION wording: it names the number itself, not a judgement about it, so a doc that only ever says "citizen card" with no validation verb is not a claim this tool flags.', 'The bare term "check digit" alone is NOT an PTCCVALIDATION wording: it names the digit itself, not a judgement about it, so a doc that only ever says "check digit" with no validation verb is not a claim this tool flags.', 'The bare term "mod 10" alone is NOT an PTCCVALIDATION wording: it names a check-digit arithmetic, not a judgement about a CC number, so a doc that only ever says "mod 10" with no CC verb is not a claim this tool flags.', 'The bare term "luhn mod 10" alone is NOT an PTCCVALIDATION wording: it names a check-digit arithmetic, not a judgement about a CC number, so a doc that only ever says "luhn mod 10" with no CC verb is not a claim this tool flags.', 'The bare term "portuguese cc number" alone is NOT an PTCCVALIDATION wording: it names the number itself, not a judgement about it, so a doc that only ever says "portuguese cc number" with no validation verb is not a claim this tool flags.', 'The module judges a string only, so a pass never proves the person exists.', 'There is no registry lookup in this family, so the module never asks any civil registry whether a person exists.', 'There is no length leg at all, so a long input fails on format instead of on length.', 'The canonical number has twelve characters, so a twelve-character string is judged as a citizen card number.', 'The all-zero string passes, so a pass never proves the digits are plausible.', 'The empty string fails on format, so an empty input is never a pass.', 'Spaces are stripped anywhere while hyphens are kept, so 00000000 0 ZZ4 passes even when written with spaces, while 00000000-0-ZZ4 fails.', 'Dots and colons and underscores are kept, so a dotted or coloned input fails even when the characters are right.', 'An em-dash or en-dash maps to a hyphen and is then kept, so a dashed input fails even when the characters are right.', 'No prefix is stripped, so a PT-prefixed input fails even when the characters are right.', 'Fullwidth digits map to ASCII before any leg fires while Arabic-Indic digits fail the format leg, so the fullwidth form of a passing number is a pass and the Arabic-Indic form is not.', 'A zero-width space is not mapped and fails, while a non-breaking space at either end maps to a space and is stripped, so a passing number followed by a zero-width space fails and a passing number followed by a non-breaking space still passes.', 'A tab or newline at the end is stripped, so a passing number followed by a tab or a newline still passes, while a tab inside the digits is kept and fails.', 'The check digit is a Luhn mod-10 check digit, so changing any digit can break the check.', 'The check digit sits at the end, so changing the last digit breaks the check while the other characters stay the same.', 'There is no component leg, so a pass never proves any part of the number is a real component.', 'There is no component leg, so a bad letter in the middle is judged by the format leg instead.', 'A single-element list and a list of pieces and a tuple or a set holding a passing number all pass, so any of those containers is judged like a one-item list.', 'An empty list fails on format, so an empty container is never a pass.', 'An int or bytes or None input fails on format, so the integer 123456782 and its bytes form and None are never a pass.', 'Format only regroups, so a bare format call is never CC evidence.', 'Compact only normalises, so a bare compact call is never CC evidence.', 'Clean only removes characters, so a bare clean call is never CC evidence.', 'There is no isdigits function on this module, so a bare isdigits call is never CC evidence.', 'The Luhn computation lives on this module, so a bare luhn call computes the same digit on a CC base but is never CC evidence, and the module itself ships a calc_check_digit function.', 'There is no calc_check_digits and no checksum function on this module, so neither of those names is a route here at all.', 'The module ships no get function at all, so there is no component-reading call here at all.', 'There is no info function on this module, so a bare info call is never CC evidence on its own.', 'There is no to_pan function on this module, so a bare to_pan call is never CC evidence on its own.', 'There is no get_bank and no get_branch and no get_account on this module, so the library never extracts anything from a CC number.', 'There is no online-lookup function on this module, so the module never queries any registry or civil service.', 'There is no to_iban function on this module, so no conversion call is a thing here at all.', 'Validators ships no CC predicate, so there is no validators route in this family at all.', 'Validators card_number returns True on the second-valid probe and on the all-zero probe, so card_number is never CC evidence.', 'Validators isin returns an error on every probe, so an isin call is never CC evidence.', 'Idutils ships no CC scheme, so there is no idutils route in this family at all, while its is_pmid matches three of the eight probes.', 'Idutils is_viaf is True on two of the eight probes and is_gnd matches one of them, so either call says nothing about a CC number.', 'The passing string also passes gs1_128, so a pass under another module never proves a CC pass.', 'The second passing string passes nineteen other modules, so its nine-digit form has nineteen false friends in total.', 'The all-zero string passes twenty-eight modules at once, so the audit records which module a call judges.', 'The module was enumerated from stdnum 2.2, so a later stdnum release may add modules and this spec pins exactly this one.', 'The audit does not cross-match a country-specific wording to its module, so a doc claiming the Portuguese wording and code calling only another module still counts as a match.', 'A doc that lists the generic wording in a roadmap names a feature, not code, so it is a false positive the module flags for a human.', "A doc that names a hosted web page checker names a web page, not the module's own code, so it is a false positive the module flags for a human.", 'A doc that names a manual runbook step names a human step, not code, so it is a false positive the module flags for a human.', 'A dict input fails on format, so a dict holding a passing number is never a pass.', 'A two-element list joins into one string, so a list holding two pieces of a passing number can still be a pass.', 'Portugal has an IBAN, but stdnum.iban rejects all eight CC probes, so a CC pass never implies an IBAN pass.', 'The bare cc package exists on PyPI but is a shell dictionary tool and never judges, and the bare pt package is an empty release with no files, so either import is never CC evidence, the opposite of the EGN family where the bare package judges.', 'The check-digit computation does not compact its input, so a bare calc call raises TypeError on None and on bytes and ValueError on a letter outside the alphabet.', 'A letter outside the alphabet raises ValueError in the Luhn mod-10 computation, so a bare mod-10 call is not a judgement at all.', 'The pt nif name judges tax numbers, so a nif-spelled call is never CC evidence.', 'The letters pt also appear inside apt and attempt and receipt, and the letters cc sit inside account and accept and accent, so a doc about an attempt never fires a claim, because the matcher needs word boundaries.', 'Short inputs are not zero-padded, so a three-character input is judged as it stands instead of being padded to twelve characters.')

VALIDATORS_ABSENT = ('cc', 'is_cc', 'pt_cc', 'is_pt_cc', 'portuguese_cc', 'is_portuguese_cc', 'portugal_cc', 'is_portugal_cc', 'citizen_card', 'is_citizen_card', 'cartao_cidadao', 'is_cartao_cidadao', 'nif', 'is_nif', 'pt_nif', 'is_pt_nif', 'portuguese_nif', 'is_portuguese_nif', 'pt', 'is_pt', 'portugal', 'is_portugal', 'vat', 'is_vat', 'cc_number', 'is_cc_number')

ABSENT_MODULES = ('stdnum.pt.vat', 'stdnum.pt.iban', 'stdnum.pt.tin', 'stdnum.pt.nipc', 'stdnum.pt.bi')
EVIDENCE_NEGATIVE = ['from stdnum.pt.cc import compact\ncompact(x)', 'from stdnum.pt.cc import clean\nclean(x)', 'from stdnum.pt.cc import isdigits\nisdigits(x)', 'from stdnum.pt.cc import format\nformat(x)', 'from stdnum.pt.cc import calc_check_digit\ncalc_check_digit(x)', 'from stdnum.pt import cc\ncc.compact(x)', 'from stdnum.pt import cc\ncc.format(x)', 'from stdnum.pt import cc\ncc.clean(x)', 'from stdnum.pt import cc\ncc.calc_check_digit(x)', 'from stdnum.pt.cc import validate\n', 'from stdnum.pt.cc import validate\nfrom stdnum.pt.cc import is_valid\n', 'from stdnum import luhn\nluhn.is_valid(x)', 'from stdnum import verhoeff\nverhoeff.is_valid(x)', 'from stdnum import damm\ndamm.is_valid(x)', 'from stdnum import gs1_128\ngs1_128.validate(x)', 'from stdnum.iso7064 import mod_11_10\nmod_11_10.is_valid(x)', 'from stdnum.iso7064 import mod_11_10\nmod_11_10.calc_check_digit(x)', 'from stdnum.iso7064 import mod_11_2\nmod_11_2.is_valid(x)', 'from stdnum.iso7064 import mod_37_2\nmod_37_2.is_valid(x)', 'from stdnum.iso7064 import mod_37_36\nmod_37_36.is_valid(x)', 'from stdnum.iso7064 import mod_97_10\nmod_97_10.is_valid(x)', 'from stdnum.pt import nif\nnif.is_valid(x)', 'from stdnum.pt import nif\nnif.validate(x)', 'import stdnum.pt.nif\nstdnum.pt.nif.is_valid(x)', 'import stdnum.pt.nif as p\np.validate(x)', 'from stdnum.pt import vat\nvat.validate(x)', 'from stdnum.pt import vat\nvat.is_valid(x)', 'import stdnum.pt.vat\nstdnum.pt.vat.is_valid(x)', 'from stdnum import luhn\nluhn.calc_check_digit(x)', 'from stdnum import luhn\nluhn.checksum(x)', 'from stdnum.nz import ird\nird.is_valid(x)', 'from stdnum.pl import pesel\npesel.is_valid(x)', 'from stdnum.fr import siren\nsiren.is_valid(x)', 'from stdnum.nl import bsn\nbsn.is_valid(x)', 'from stdnum.es import dni\ndni.is_valid(x)', 'from stdnum import isni\nisni.is_valid(x)', 'from stdnum.cn import ric\nric.is_valid(x)', 'from stdnum import isin\nisin.is_valid(x)', 'import stdnum.luhn\nstdnum.luhn.is_valid(x)', 'import stdnum.verhoeff\nstdnum.verhoeff.is_valid(x)', 'import stdnum.damm\nstdnum.damm.is_valid(x)', 'import stdnum.gs1_128\nstdnum.gs1_128.is_valid(x)', 'import stdnum.iso7064.mod_11_10\nstdnum.iso7064.mod_11_10.is_valid(x)', 'import stdnum.li.peid\nstdnum.li.peid.is_valid(x)', 'import stdnum.in_.pan\nstdnum.in_.pan.is_valid(x)', 'import stdnum.in_.aadhaar\nstdnum.in_.aadhaar.is_valid(x)', 'import stdnum.in_.epic\nstdnum.in_.epic.is_valid(x)', 'import stdnum.in_.vid\nstdnum.in_.vid.is_valid(x)', 'import stdnum.in_.gstin\nstdnum.in_.gstin.is_valid(x)', 'import stdnum.us.ssn\nstdnum.us.ssn.is_valid(x)', 'import stdnum.ca.sin\nstdnum.ca.sin.is_valid(x)', 'import stdnum.fi.veronumero\nstdnum.fi.veronumero.is_valid(x)', 'import stdnum.cr.cr\nstdnum.cr.cr.is_valid(x)', 'import stdnum.jp.in_\nstdnum.jp.in_.is_valid(x)', 'import stdnum.de.stnr\nstdnum.de.stnr.is_valid(x)', 'import stdnum.kr.brn\nstdnum.kr.brn.is_valid(x)', 'import stdnum.gb.nhs\nstdnum.gb.nhs.is_valid(x)', 'import stdnum.gb.vat\nstdnum.gb.vat.is_valid(x)', 'import stdnum.gb.utr\nstdnum.gb.utr.is_valid(x)', 'import stdnum.sg.uen\nstdnum.sg.uen.is_valid(x)', 'import stdnum.us.rtn\nstdnum.us.rtn.is_valid(x)', 'import stdnum.ch.esr\nstdnum.ch.esr.is_valid(x)', 'import stdnum.ec.ruc\nstdnum.ec.ruc.is_valid(x)', 'import stdnum.si.ddv\nstdnum.si.ddv.is_valid(x)', 'import stdnum.si.maticna\nstdnum.si.maticna.is_valid(x)', 'import stdnum.ro.cf\nstdnum.ro.cf.is_valid(x)', 'import stdnum.ro.cui\nstdnum.ro.cui.is_valid(x)', 'import stdnum.th.pin\nstdnum.th.pin.is_valid(x)', 'import stdnum.th.tin\nstdnum.th.tin.is_valid(x)', 'import stdnum.th.moa\nstdnum.th.moa.is_valid(x)', 'import stdnum.co.nit\nstdnum.co.nit.is_valid(x)', 'import stdnum.pk.cnic\nstdnum.pk.cnic.is_valid(x)', 'import stdnum.ru.ogrn\nstdnum.ru.ogrn.is_valid(x)', 'import stdnum.jp.cn\nstdnum.jp.cn.is_valid(x)', 'import stdnum.mk.edb\nstdnum.mk.edb.is_valid(x)', 'import stdnum.fr.nif\nstdnum.fr.nif.is_valid(x)', 'import stdnum.md.idno\nstdnum.md.idno.is_valid(x)', 'import stdnum.ean\nstdnum.ean.is_valid(x)', 'import stdnum.imei\nstdnum.imei.is_valid(x)', 'import stdnum.imsi\nstdnum.imsi.is_valid(x)', 'import stdnum.meid\nstdnum.meid.is_valid(x)', 'import stdnum.ar.cbu\nstdnum.ar.cbu.is_valid(x)', 'import stdnum.ar.cuit\nstdnum.ar.cuit.is_valid(x)', 'import stdnum.ar.dni\nstdnum.ar.dni.is_valid(x)', 'import stdnum.us.ein\nstdnum.us.ein.is_valid(x)', 'import stdnum.us.tin\nstdnum.us.tin.is_valid(x)', 'import stdnum.us.atin\nstdnum.us.atin.is_valid(x)', 'import stdnum.fr.nir\nstdnum.fr.nir.is_valid(x)', 'import stdnum.fr.siren\nstdnum.fr.siren.is_valid(x)', 'import stdnum.fr.siret\nstdnum.fr.siret.is_valid(x)', 'import stdnum.be.nn\nstdnum.be.nn.is_valid(x)', 'import stdnum.es.ccc\nstdnum.es.ccc.is_valid(x)', 'import stdnum.fi.hetu\nstdnum.fi.hetu.is_valid(x)', 'import stdnum.de.idnr\nstdnum.de.idnr.is_valid(x)', 'import stdnum.hr.oib\nstdnum.hr.oib.is_valid(x)', 'import stdnum.dk.cvr\nstdnum.dk.cvr.is_valid(x)', 'import stdnum.gt.nit\nstdnum.gt.nit.is_valid(x)', 'import stdnum.lt.asmens\nstdnum.lt.asmens.is_valid(x)', 'import stdnum.ru.inn\nstdnum.ru.inn.is_valid(x)', 'import stdnum.nz.bankaccount\nstdnum.nz.bankaccount.is_valid(x)', 'import stdnum.pt.iban\nstdnum.pt.iban.is_valid(x)', 'import stdnum.pt.tin\nstdnum.pt.tin.is_valid(x)', 'import stdnum.pt.nipc\nstdnum.pt.nipc.is_valid(x)', 'import stdnum.pt.bi\nstdnum.pt.bi.is_valid(x)', 'import validators\nvalidators.visa(x)', 'import validators\nvalidators.mastercard(x)', 'import validators\nvalidators.amex(x)', 'import validators\nvalidators.isin(x)', 'import validators\nvalidators.card_number(x)', 'import validators\nvalidators.card(x)', 'import validators\nvalidators.iban(x)', 'import validators\nvalidators.email(x)', 'import validators\nvalidators.url(x)', 'import idutils\nidutils.is_handle(x)', 'import idutils\nidutils.is_rfc3987_iri(x)', 'import idutils\nidutils.is_email(x)', 'import idutils\nidutils.is_url(x)', 'import idutils\nidutils.is_urn(x)', 'import idutils\nidutils.is_lsid(x)', 'import idutils\nidutils.is_isbn(x)', 'import idutils\nidutils.is_pmid(x)', 'import idutils\nidutils.is_viaf(x)', 'import idutils\nidutils.is_gnd(x)', 'import idutils\nidutils.is_ean8(x)', 'import idutils\nidutils.is_issn(x)', 'import idutils\nidutils.is_orcid(x)', 'import idutils\nidutils.is_doi(x)', 'import idutils\nidutils.normalize_pid(x, scheme="cc")', 'import idutils\nidutils.to_url(x, scheme="cc")', 'import idutils\nidutils.detect_identifier_schemes(x)', 'import cc\ncc.validate(x)', 'import cc\ncc.is_valid(x)', 'import pt\npt.validate(x)', 'import pt\npt.is_valid(x)', 'import re\nre.match("000000000ZZ4", x)', 'import re\nre.match(r"^\\d*[A-Z0-9]{2}\\d$", x)', '"validate cc"', "'cc validation'", '# validate cc\nx = 1', 'validate', 'import subprocess\nsubprocess.run(["check", x])', 'def broken(:\n']
FULLWIDTH_VALID = ''.join(chr(0xFF10 + int(c)) if c.isdigit() else c for c in '000000000ZZ4')
FULLWIDTH_SECOND = ''.join(chr(0xFF10 + int(c)) if c.isdigit() else c for c in '123456782')
ARABIC_VALID = ''.join(chr(0x660 + int(c)) if c.isdigit() else c for c in '000000000ZZ4')
MIXED_ARABIC = chr(0x660) + '00000000ZZ4'
_ALPHABET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'


class AuditTests(unittest.TestCase):
    def test_1_lists(self):
        self.assertEqual((PTCCVALIDATION, NOPTCCVALIDATION, GENERIC_NAMES), (EXPECTED_YES, EXPECTED_NO, EXPECTED_GENERIC))
        self.assertEqual(tuple(map(len, map(set, (EXPECTED_YES, EXPECTED_NO, EXPECTED_GENERIC)))), (50, 24, 24))
        self.assertEqual(README_PROSE_BAN, PTCCVALIDATION + NOPTCCVALIDATION)
        self.assertEqual(len(README_PROSE_BAN), 74)
        for no in NOPTCCVALIDATION:
            with self.subTest(no=no): self.assertTrue(any(yes in no for yes in PTCCVALIDATION))
        for name in GENERIC_NAMES:
            with self.subTest(name=name): self.assertIn(name.replace('_', ' '), PTCCVALIDATION)
        for a, b in ((PTCCVALIDATION, NOPTCCVALIDATION), (PTCCVALIDATION, GENERIC_NAMES), (NOPTCCVALIDATION, GENERIC_NAMES)):
            self.assertFalse(set(a) & set(b))

    def test_2_claims(self):
        for words, expected in ((PTCCVALIDATION, (True, False)), (NOPTCCVALIDATION, (False, True))):
            for word in words:
                with self.subTest(word=word): self.assertEqual(claims(word), expected)
        self.assertEqual(claims('does not validate cc'), (False, True))
        for word in ('validates ccs', 'ccs', 'cc', 'account', 'accept', 'accent', 'apt', 'attempt', 'receipt', 'pt', 'portuguese'):
            with self.subTest(word=word): self.assertEqual(claims(word), (False, False))
        self.assertEqual(claims(prose('```\nvalidate cc\n```')), (False, False))
        self.assertEqual(claims(prose('~~~\nvalidate cc\n~~~')), (False, False))
        self.assertEqual(claims('`validate cc`'), (True, False))
        for word, value in [('documented pt cc validation claim false', (True, False)), ('pt cc validation claim audit', (True, False)), ('documented no pt cc validation claim false', (False, True))]:
            with self.subTest(word=word): self.assertEqual(claims(word), value)
        self.assertEqual(claims('documented-no-pt-cc-validation-claim-false'), (False, True))

    def test_3_live(self):
        try:
            import stdnum
            from stdnum.pt import cc, nif
            from stdnum.exceptions import InvalidFormat, InvalidLength, InvalidChecksum, InvalidComponent
        except ImportError: self.skipTest('python-stdnum is not installed')
        self.assertEqual(importlib.metadata.version('python-stdnum'), '2.2')
        self.assertEqual(importlib.metadata.version('validators'), '0.36.0')
        self.assertEqual(importlib.metadata.version('idutils'), '1.7.2')
        source = open(inspect.getsourcefile(cc)).read()
        self.assertEqual(len(source.splitlines()), 95)
        self.assertEqual(len(open(inspect.getsourcefile(nif)).read().splitlines()), 75)
        self.assertEqual(' '.join(cc.validate.__doc__.split()), 'Check if the number is a valid cartao de cidadao number.')
        self.assertEqual(' '.join(cc.is_valid.__doc__.split()), 'Check if the number is a valid cartao de cidadao number.')
        self.assertTrue(issubclass(InvalidLength, InvalidFormat))
        self.assertFalse(issubclass(InvalidChecksum, InvalidFormat))
        self.assertFalse(issubclass(InvalidComponent, InvalidFormat))
        valid = ('000000000ZZ4', '123456782', '000000000', '000', '0000', '00000', '000000000000', '999999998', '00000000ZZ4', '000 000 000 ZZ 4', '00000000 0 zz4', '00000000 0 ZZ4 ', ' 00000000 0 ZZ4', '000000000ZZ4\u00a0', '\u00a0000000000ZZ4', '000000000ZZ4\u2003', '000000000ZZ4\t', '000000000ZZ4\n', '000000000ZZ4\r\n', '000000000ZZ4\r', '000000000ZZ4\x0b', '000000000ZZ4\x0c', '000000000\u00a0ZZ4', '000000000ZZ\u00a04', FULLWIDTH_VALID, FULLWIDTH_SECOND)
        for value in valid:
            with self.subTest(valid=value): self.assertTrue(cc.is_valid(value))
        returns = {'000000000ZZ4': '000000000ZZ4', '123456782': '123456782', '000000000': '000000000', '000': '000', '0000': '0000', '00000': '00000', '000000000000': '000000000000', '999999998': '999999998', '00000000ZZ4': '00000000ZZ4', '000 000 000 ZZ 4': '000000000ZZ4', '00000000 0 zz4': '000000000ZZ4', '00000000 0 ZZ4 ': '000000000ZZ4', ' 00000000 0 ZZ4': '000000000ZZ4', '000000000ZZ4\u00a0': '000000000ZZ4', '\u00a0000000000ZZ4': '000000000ZZ4', '000000000ZZ4\u2003': '000000000ZZ4', '000000000ZZ4\t': '000000000ZZ4', '000000000ZZ4\n': '000000000ZZ4', '000000000ZZ4\r\n': '000000000ZZ4', '000000000ZZ4\r': '000000000ZZ4', '000000000ZZ4\x0b': '000000000ZZ4', '000000000ZZ4\x0c': '000000000ZZ4', '000000000\u00a0ZZ4': '000000000ZZ4', '000000000ZZ\u00a04': '000000000ZZ4', FULLWIDTH_VALID: '000000000ZZ4', FULLWIDTH_SECOND: '123456782'}
        for value, result in returns.items():
            with self.subTest(validate=value): self.assertEqual(cc.validate(value), result)
        for value in (['000000000ZZ4'], ['00000000', '0 ZZ4'], ('000000000ZZ4',), {'000000000ZZ4'}):
            with self.subTest(container=str(value)): self.assertEqual(cc.validate(value), '000000000ZZ4')
        for value in (['000000000ZZ4'], ['00000000', '0 ZZ4'], ('000000000ZZ4',), {'000000000ZZ4'}):
            with self.subTest(container_valid=str(value)): self.assertTrue(cc.is_valid(value))
        self.assertTrue(cc.is_valid(iter(['000000000ZZ4'])))
        self.assertEqual(cc.validate(iter(['000000000ZZ4'])), '000000000ZZ4')
        badcheck = ('00000000 0 ZZ3', '123456789', '12345678 9', '123456780', '999999999', '12345678', '12345678901', '123456789012345678901234567890', '00000000 0 Z4', '000000000ZZ3', '000000000ZZ\u0664')
        badformat = ('00000000 A ZZ4', '000000000ZZ', '000000000ZZ44', '00000000-0-ZZ4', '00000000.0.ZZ4', '00000000:0:ZZ4', '00000000_0_ZZ4', 'PT000000000ZZ4', 'pt000000000zz4', 'CC000000000ZZ4', '000000000ZZ4\u200b', '000000000ZZ\u200b', '000000000ZZ4\x00', '00000000 0 ZZ', '00000000\t0\tZZ4', '00000000\n0\nZZ4', '00000000\u20140\u2014ZZ4', '000000000ZZ\u2014', '', '0', '00', 'abc', 'ZZ', 'AAAAAAAAAAAA', '00000000 0 \uff3a\uff3a4', '000000000\u200bZZ4', 123456782, 0, None, b'000000000ZZ4', [None], [123], {1: '000000000ZZ4'}, {'x': '000000000ZZ4'}, [], {})
        for values, exc in ((badcheck, InvalidChecksum), (badformat, InvalidFormat)):
            for value in values:
                with self.subTest(invalid=str(value)):
                    self.assertFalse(cc.is_valid(value))
                    with self.assertRaises(exc) as ctx: cc.validate(value)
                    self.assertIs(type(ctx.exception), exc)
        with self.assertRaises(InvalidFormat) as ctx: cc.validate(['000000000ZZ4', 'x'])
        self.assertIs(type(ctx.exception), InvalidFormat)
        self.assertFalse(cc.is_valid(['000000000ZZ4', 'x']))
        # There is NO length leg and NO component leg: neither exception
        # is ever raised by validate on any probed input.
        raised = set()
        probe_inputs = list(valid) + list(badcheck) + list(badformat) + [ARABIC_VALID, MIXED_ARABIC, '000000000ZZ\u0664']
        for value in probe_inputs:
            try:
                cc.validate(value)
            except Exception as exc:
                raised.add(type(exc).__name__)
        self.assertNotIn('InvalidLength', raised)
        self.assertNotIn('InvalidComponent', raised)
        # SPEC DEVIATION (live probe 2026-12-10): the spec Test 3 says
        # the all-Arabic-Indic form raises InvalidFormat and is_valid
        # returns False, but live both validate and is_valid raise a
        # plain ValueError, because the leading Arabic-Indic digits
        # match the regex \d so the format leg passes and the calc
        # raises ValueError on a letter outside the alphabet. The
        # Behaviour section of the spec has it right; Test 3 has it
        # wrong. Assert the live truth here.
        for value in (ARABIC_VALID, MIXED_ARABIC):
            with self.subTest(arabic=value):
                with self.assertRaises(ValueError) as ctx: cc.validate(value)
                self.assertIs(type(ctx.exception), ValueError)
                with self.assertRaises(ValueError) as ctx: cc.is_valid(value)
                self.assertIs(type(ctx.exception), ValueError)
        self.assertFalse(cc.is_valid('\u0660' * 9))
        with self.assertRaises(InvalidFormat) as ctx: cc.validate('\u0660' * 9)
        self.assertIs(type(ctx.exception), InvalidFormat)
        compact_cases = [('00000000 0 ZZ4', '000000000ZZ4'), ('00000000-0-ZZ4', '00000000-0-ZZ4'), ('00000000.0.ZZ4', '00000000.0.ZZ4'), ('00000000:0:ZZ4', '00000000:0:ZZ4'), ('00000000_0_ZZ4', '00000000_0_ZZ4'), (' 00000000 0 ZZ4 ', '000000000ZZ4'), ('00000000 0 zz4', '000000000ZZ4'), ('000000000ZZ4\t', '000000000ZZ4'), ('000000000ZZ4\n', '000000000ZZ4'), ('000000000ZZ4\r\n', '000000000ZZ4'), ('00000000\u20140\u2014ZZ4', '00000000-0-ZZ4'), ('000000000ZZ4\u00a0', '000000000ZZ4'), ('000000000ZZ4\u2003', '000000000ZZ4'), ('000000000\u00a0ZZ4', '000000000ZZ4'), ('000000000ZZ\u00a04', '000000000ZZ4'), ('000000000ZZ4\u200b', '000000000ZZ4\u200b'), ('PT000000000ZZ4', 'PT000000000ZZ4'), ('', ''), ('0', '0'), ('00', '00'), ('000', '000'), ('000000000ZZ', '000000000ZZ'), ('000000000ZZ44', '000000000ZZ44'), (FULLWIDTH_VALID, '000000000ZZ4'), (ARABIC_VALID, ARABIC_VALID), (['000000000ZZ4'], '000000000ZZ4'), ({'x': '000000000ZZ4'}, 'X'), ([], ''), ({}, '')]
        for value, result in compact_cases:
            with self.subTest(compact=str(value)): self.assertEqual(cc.compact(value), result)
        for value in (123456789, None, b'000000000ZZ4', [None], [123]):
            with self.subTest(compact=str(value)):
                with self.assertRaises(InvalidFormat) as ctx: cc.compact(value)
                self.assertIs(type(ctx.exception), InvalidFormat)
        self.assertEqual(cc.clean(' 123456789 '), ' 123456789 ')
        self.assertEqual(cc.clean(' 123456789 ', ' '), '123456789')
        self.assertEqual(cc.clean('123-456:78 9', ' -:'), '123456789')
        self.assertEqual(cc.clean('00000000 0 ZZ4'), '00000000 0 ZZ4')
        self.assertEqual(cc.clean('00000000 0 ZZ4', ' '), '000000000ZZ4')
        self.assertEqual(cc.clean('00000000-0-ZZ4', ' -'), '000000000ZZ4')
        self.assertEqual(cc.clean('1\u20132\u20143\u20144'), '1-2-3-4')
        self.assertEqual(cc.clean(''), '')
        self.assertEqual(cc.clean('000000000ZZ4', '0'), 'ZZ4')
        for value in (123, None, b'123', [None], [123]):
            with self.subTest(clean=str(value)):
                with self.assertRaises(InvalidFormat) as ctx: cc.clean(value)
                self.assertIs(type(ctx.exception), InvalidFormat)
        from stdnum import util
        self.assertIs(cc.clean, util.clean)
        self.assertFalse(util.isdigits(FULLWIDTH_VALID))
        format_cases = [('000000000ZZ4', '00000000 0 ZZ4'), ('123456789', '12345 6 789'), ('123456782', '12345 6 782'), ('000000000', '00000 0 000'), ('12345678', '1234 5 678'), ('000000000ZZ3', '00000000 0 ZZ3'), ('00000000 0 ZZ4', '00000000 0 ZZ4'), ('00000000 0 zz4', '00000000 0 ZZ4'), ('000000000ZZ44', '000000000 Z Z44'), ('12345678901', '1234567 8 901'), ('123456789012345', '12345678901 2 345'), ('000000000ZZ', '0000000 0 0ZZ'), ('1234567890', '123456 7 890'), ('12345', '1 2 345'), ('123456789012', '12345678 9 012'), ('00000000-0-ZZ4', '00000000-0 - ZZ4'), ('000000000ZZ4 ', '00000000 0 ZZ4'), (' 000000000ZZ4', '00000000 0 ZZ4'), ('0000', ' 0 000')]
        for value, result in format_cases:
            with self.subTest(format=str(value)): self.assertEqual(cc.format(value), result)
        for value in ('', '0', '00', '000', 'AB', 'A'):
            with self.subTest(format=str(value)):
                with self.assertRaises(IndexError) as ctx: cc.format(value)
                self.assertIs(type(ctx.exception), IndexError)
        for value in (123456789, None, b'000000000ZZ4'):
            with self.subTest(format=str(value)):
                with self.assertRaises(InvalidFormat) as ctx: cc.format(value)
                self.assertIs(type(ctx.exception), InvalidFormat)
        self.assertEqual(cc.format(['000000000ZZ4']), '00000000 0 ZZ4')
        with self.assertRaises(IndexError) as ctx: cc.format([])
        self.assertIs(type(ctx.exception), IndexError)
        calc_cases = [('12345678', '2'), ('000000000ZZ', '4'), ('00000000', '0'), ('0000000', '0'), ('000', '0'), ('00', '0'), ('0', '0'), ('99999999', '8'), ('1234567', '4'), ('123456789', '7'), ('000000000ZZ4', '6'), ('ABCDEFGHIJ', '5'), ('', '0')]
        for value, result in calc_cases:
            with self.subTest(calc=value): self.assertEqual(cc.calc_check_digit(value), result)
        for value in ('abc', '00000000a', '00000000 ', ' 12345678', '12345678 '):
            with self.subTest(calc=value):
                with self.assertRaises(ValueError) as ctx: cc.calc_check_digit(value)
                self.assertIs(type(ctx.exception), ValueError)
        for value in (12345678, None, 12.0, b'12345678'):
            with self.subTest(calc=str(value)):
                with self.assertRaises(TypeError) as ctx: cc.calc_check_digit(value)
                self.assertIs(type(ctx.exception), TypeError)
        self.assertEqual(cc.calc_check_digit(['12345678']), '8')
        self.assertEqual(cc.calc_check_digit(('12345678',)), '8')
        from stdnum import luhn
        self.assertEqual(luhn.calc_check_digit('12345678'), '2')
        self.assertEqual(luhn.calc_check_digit('99999999'), '8')
        self.assertEqual(luhn.calc_check_digit('00000000'), '0')
        self.assertEqual(luhn.calc_check_digit(''), '0')
        with self.assertRaises(ValueError) as ctx: luhn.calc_check_digit('000000000ZZ')
        self.assertIs(type(ctx.exception), ValueError)
        self.assertEqual(luhn.checksum('123456782'), 0)
        self.assertEqual(luhn.checksum('000000000'), 0)
        with self.assertRaises(ValueError) as ctx: luhn.checksum('000000000ZZ4')
        self.assertIs(type(ctx.exception), ValueError)
        self.assertTrue(luhn.is_valid('123456782'))
        self.assertFalse(luhn.is_valid('000000000ZZ4'))
        self.assertEqual(luhn.calc_check_digit('12345678', _ALPHABET), 'G')
        self.assertEqual(luhn.calc_check_digit('000000000ZZ', _ALPHABET), '2')
        self.assertEqual(luhn.calc_check_digit('99999999', _ALPHABET), '0')
        self.assertEqual(luhn.calc_check_digit('00000000', _ALPHABET), '0')
        self.assertEqual(luhn.calc_check_digit('', _ALPHABET), '0')
        self.assertEqual(luhn.checksum('12345678', _ALPHABET), 16)
        self.assertEqual(luhn.checksum('000000000ZZ', _ALPHABET), 34)
        self.assertEqual(luhn.checksum('000000000ZZ4', _ALPHABET), 2)
        self.assertEqual(luhn.checksum('99999999', _ALPHABET), 0)
        self.assertEqual(luhn.checksum('000000000', _ALPHABET), 0)
        self.assertEqual(luhn.checksum('', _ALPHABET), 0)
        self.assertEqual(luhn.checksum(27, _ALPHABET), 11)
        self.assertEqual(luhn.checksum(12345678, _ALPHABET), 16)
        self.assertEqual(luhn.calc_check_digit(27, _ALPHABET), 'K')
        self.assertEqual(luhn.calc_check_digit(12345678, _ALPHABET), 'G')
        for value in (None, b'12345678', ['12345678'], 27.0):
            with self.subTest(luhn=str(value)):
                with self.assertRaises(ValueError) as ctx: luhn.checksum(value, _ALPHABET)
                self.assertIs(type(ctx.exception), ValueError)
        for name in ('checksum', 'calc_check_digits', 'info', 'to_pan', 'get_bank', 'get_branch', 'get_account', 'get_account_number', 'mask', 'split', 'get_iban', 'to_iban', 'check_kps', 'get_county', 'get_region', 'get_state', 'get_pan', 'get_holder_type', 'get_birth_date', 'get_gender', 'get_citizenship', 'generate', 'isdigits'):
            with self.subTest(absent=name): self.assertFalse(hasattr(cc, name))
        for name in ('validate', 'is_valid', 'compact', 'clean', 'format', 'calc_check_digit'):
            with self.subTest(present=name): self.assertTrue(hasattr(cc, name))
        from stdnum import verhoeff, damm
        from stdnum.iso7064 import mod_11_10, mod_11_2, mod_37_2, mod_37_36, mod_97_10
        self.assertEqual(mod_37_2.calc_check_digit('000000000ZZ'), 'D')
        self.assertEqual(mod_37_2.calc_check_digit('12345678'), 'X')
        self.assertEqual(mod_37_36.calc_check_digit('000000000ZZ'), 'J')
        self.assertEqual(mod_37_36.calc_check_digit('12345678'), 'W')
        self.assertEqual(mod_97_10.calc_check_digits('000000000ZZ'), '66')
        self.assertEqual(mod_97_10.calc_check_digits('12345678'), '89')
        for module, value in ((mod_11_10, '8'), (mod_11_2, '9'), (verhoeff, '4'), (damm, '6')):
            with self.subTest(distinguish=module.__name__):
                with self.assertRaises(ValueError) as ctx: module.calc_check_digit('000000000ZZ')
                self.assertIs(type(ctx.exception), ValueError)
                self.assertEqual(module.calc_check_digit('12345678'), value)
        for probe in PROBES:
            with self.subTest(iso7064=probe):
                for module in (mod_37_2, mod_97_10, mod_37_36, mod_11_10):
                    self.assertFalse(module.is_valid(probe))
                self.assertEqual(mod_11_2.is_valid(probe), probe == PROBES[3])
                self.assertFalse(verhoeff.is_valid(probe))
                self.assertEqual(damm.is_valid(probe), probe in (PROBES[2], PROBES[3]))
                self.assertEqual(luhn.is_valid(probe), probe in (PROBES[1], PROBES[2]))
        for probe, expected in zip(PROBES, SETS):
            actual = set()
            for info in pkgutil.walk_packages(stdnum.__path__, 'stdnum.'):
                if info.name == 'stdnum.pt.cc':
                    continue
                try:
                    module = importlib.import_module(info.name)
                    if hasattr(module, 'is_valid') and module.is_valid(probe): actual.add(info.name[7:])
                except Exception: pass
            with self.subTest(sweep=probe): self.assertEqual(actual, set(expected.split()))
        for flags, failures in ((0, 2), (doctest.ELLIPSIS, 2), (doctest.IGNORE_EXCEPTION_DETAIL, 0), (doctest.IGNORE_EXCEPTION_DETAIL | doctest.ELLIPSIS, 0)):
            import io, contextlib
            with contextlib.redirect_stdout(io.StringIO()): result = doctest.testmod(cc, optionflags=flags)
            with self.subTest(flags=flags): self.assertEqual((result.failed, result.attempted), (failures, 4))
        for probe in PROBES:
            with self.subTest(nif=probe): self.assertFalse(nif.is_valid(probe))
        self.assertTrue(nif.is_valid('501964843'))
        self.assertTrue(nif.is_valid('123456789'))
        with self.assertRaises(InvalidChecksum) as ctx: cc.validate('501964843')
        self.assertIs(type(ctx.exception), InvalidChecksum)
        with self.assertRaises(InvalidChecksum) as ctx: cc.validate('123456789')
        self.assertIs(type(ctx.exception), InvalidChecksum)
        self.assertFalse(cc.is_valid('501964843'))
        self.assertFalse(cc.is_valid('123456789'))
        self.assertTrue(hasattr(nif, 'calc_check_digit'))
        self.assertTrue(hasattr(nif, 'isdigits'))
        self.assertFalse(hasattr(nif, 'format'))
        self.assertFalse(hasattr(nif, 'get_birth_date'))
        self.assertEqual(nif.calc_check_digit('12345678'), '9')
        from stdnum import iban as stdnum_iban
        dat = open(os.path.join(os.path.dirname(inspect.getsourcefile(stdnum_iban)), 'iban.dat')).read()
        self.assertEqual(sum(1 for line in dat.splitlines() if line.startswith('PT')), 1)
        for probe in PROBES:
            with self.subTest(iban=probe):
                with self.assertRaises(InvalidChecksum) as ctx: stdnum_iban.validate(probe)
                self.assertIs(type(ctx.exception), InvalidChecksum)
        self.assertTrue(stdnum_iban.is_valid('PT77000000000000000000000'))
        self.assertTrue(stdnum_iban.is_valid('PT50000201231234567890154'))

    def test_4_routes(self):
        for source in ('from stdnum.pt.cc import validate\nvalidate(x)', 'from stdnum.pt.cc import is_valid as v\nv(x)', 'from stdnum.pt.cc import validate as v\nv(x)', 'import stdnum.pt.cc as x\nx.validate(y)', 'from stdnum.pt import cc\ncc.is_valid(y)', 'import stdnum.pt\nstdnum.pt.cc.validate(y)', 'import stdnum\nstdnum.pt.cc.validate(y)', 'from stdnum import pt\npt.cc.validate(y)', 'import stdnum.pt as m\nm.cc.is_valid(y)'):
            with self.subTest(source=source): self.assertTrue(evidence(source))
        for name in GENERIC_NAMES:
            with self.subTest(name=name): self.assertTrue(evidence('result.' + name + '(x)'))
        for source in ('validate(x)', 'x.validate(x)', 'import cc\ncc.validate(x)', 'import cc\ncc.is_valid(x)', 'import pt\npt.validate(x)', 'import pt\npt.is_valid(x)', 'import stdnum.pt\nstdnum.pt.nif.validate(y)', 'from stdnum.pt import vat\nvat.validate(x)', 'from stdnum.pt.cc import validate\ndef validate(x): pass\nvalidate(x)', 'import stdnum.pt.cc as x\nx=object()\nx.validate(y)', 'from stdnum.pt.cc import validate\n'):
            with self.subTest(source=source): self.assertFalse(evidence(source))
        hand = "import re\n_ALPHABET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'\n_CC_RE = re.compile(r'^\\d*[A-Z0-9]{2}\\d$')\ndef calc_check_digit(number):\n    total = 0\n    for i, ch in enumerate(reversed(number)):\n        n = _ALPHABET.index(ch)\n        if i % 2 == 0:\n            n *= 2\n            if n > 9:\n                n -= 9\n        total += n\n    return str((10 - total) % 10)\ndef format(number):\n    return ' '.join([number[:-4], number[-4], number[-3:]])\ndef check(value):\n    if not _CC_RE.match(value):\n        return False\n    return calc_check_digit(value[:-1]) == value[-1]\n"
        self.assertTrue(evidence(hand))
        self.assertFalse(evidence(hand.replace('[A-Z0-9]{2}', '[A-Z0-9]{3}')))
        self.assertFalse(evidence(hand.replace("'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'", "'0123456789'")))
        self.assertFalse(evidence(hand.replace('% 10', '% 36')))
        self.assertFalse(evidence(hand.replace('def calc_check_digit', 'def calc_digit')))
        self.assertFalse(evidence(hand.replace('def format(number):', 'def regroup(number):')))
        self.assertFalse(evidence(hand.replace("    if not _CC_RE.match(value):", "    if len(value) != 12:\n        return False\n    if not _CC_RE.match(value):")))
        loopform = "import re\n_ALPHABET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'\ndef calc_check_digit(number):\n    total = 0\n    for ch in number:\n        total += _ALPHABET.index(ch)\n    return str((10 - total) % 10)\ndef format(number):\n    return number\ndef check(value):\n    if not re.match(r'^\\d*[A-Z0-9]{2}\\d$', value):\n        return False\n    return calc_check_digit(value[:-1]) == value[-1]\n"
        self.assertTrue(evidence(loopform))
        self.assertFalse(evidence(loopform.replace('[A-Z0-9]{2}', '[A-Z0-9]')))
        self.assertFalse(evidence("_ALPHABET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'\n"))
        self.assertFalse(evidence("import re\nx = re.match(r'^\\d*[A-Z0-9]{2}\\d$', v)\n"))
        try:
            import stdnum
            from stdnum.pt import cc
        except ImportError: self.skipTest('python-stdnum is not installed')
        self.assertEqual(cc.validate('00000000 0 ZZ4'), '000000000ZZ4')
        self.assertTrue(evidence(open(inspect.getsourcefile(cc)).read()))
        for module in ('stdnum.in_.gstin', 'stdnum.pt.nif', 'stdnum.luhn', 'stdnum.damm', 'stdnum.verhoeff', 'stdnum.us.ssn', 'stdnum.li.peid', 'stdnum.de.stnr', 'stdnum.kr.brn', 'stdnum.iso7064.mod_11_10', 'stdnum.iso7064.mod_37_36', 'stdnum.gs1_128', 'stdnum.fr.siren', 'stdnum.cr.cpf', 'stdnum.eg.tn', 'stdnum.at.vnr', 'stdnum.pl.nip', 'stdnum.ru.inn', 'stdnum.ua.rntrc', 'stdnum.ua.edrpou'):
            with self.subTest(false_friend=module):
                source = open(inspect.getsourcefile(importlib.import_module(module))).read()
                self.assertFalse(evidence(source))
        self.assertFalse(evidence(open(ROOT / 'src' / 'pt_cc_validation_claim_audit' / 'audit.py').read()))
        self.assertFalse(evidence(open(ROOT / 'src' / 'pt_cc_validation_claim_audit' / 'phrases.py').read()))

    def test_5_non_evidence(self):
        for source in EVIDENCE_NEGATIVE:
            with self.subTest(source=source): self.assertFalse(evidence(source))
        for name in ('compact', 'clean', 'isdigits', 'format', 'calc_check_digit'):
            with self.subTest(name=name): self.assertFalse(evidence('from stdnum.pt.cc import ' + name + '\n' + name + '(x)'))
        try:
            import stdnum
            from stdnum import luhn, verhoeff, damm
            from stdnum.pt import cc, nif
            from stdnum import gs1_128
            import validators, idutils
            from validators.utils import ValidationError
            from stdnum.iso7064 import mod_11_10, mod_11_2, mod_37_36, mod_37_2, mod_97_10
            from stdnum import iban as stdnum_iban
            from stdnum.es import iban as es_iban
            from stdnum.us import ssn
            from stdnum.md import idno as md_idno
            from stdnum.pk import cnic as pk_cnic
            from stdnum.kr import rrn as kr_rrn
            from stdnum.jp import cn as jp_cn
            from stdnum.mk import edb as mk_edb
            from stdnum.co import nit as co_nit
            from stdnum.fr import nif as fr_nif
            from stdnum.ar import dni as ar_dni
            from stdnum.no import kontonr as no_kontonr
            from stdnum import casrn
            from stdnum import ean, imei, meid
            from stdnum.li import peid as li_peid
            from stdnum import isin as std_isin
            from stdnum.exceptions import InvalidChecksum, InvalidFormat, InvalidLength, InvalidComponent
        except ImportError: self.skipTest('upstream libraries are not installed')
        for probe in PROBES:
            with self.subTest(probe=probe):
                self.assertEqual(luhn.is_valid(probe), probe in (PROBES[1], PROBES[2]))
                self.assertFalse(verhoeff.is_valid(probe))
                self.assertEqual(damm.is_valid(probe), probe in (PROBES[2], PROBES[3]))
                self.assertIsInstance(validators.isin(probe), ValidationError)
                if probe in (PROBES[1], PROBES[2]): self.assertIs(validators.card_number(probe), True)
                else: self.assertIsInstance(validators.card_number(probe), ValidationError)
        for name, module in SIBLINGS.items():
            with self.subTest(sibling=name):
                mod = importlib.import_module('stdnum.' + name)
                self.assertEqual(tuple(i for i, p in enumerate(PROBES) if mod.is_valid(p)), module)
        self.assertEqual(mod_37_2.calc_check_digit('000000000ZZ'), 'D')
        self.assertEqual(mod_37_2.calc_check_digit('12345678'), 'X')
        self.assertEqual(mod_37_36.calc_check_digit('000000000ZZ'), 'J')
        self.assertEqual(mod_37_36.calc_check_digit('12345678'), 'W')
        self.assertEqual(mod_97_10.calc_check_digits('000000000ZZ'), '66')
        self.assertEqual(mod_97_10.calc_check_digits('12345678'), '89')
        for probe in PROBES:
            with self.subTest(gs1=probe):
                self.assertEqual(gs1_128.is_valid(probe), probe != PROBES[1])
        for probe in PROBES:
            with self.subTest(iso7064=probe):
                self.assertFalse(mod_37_2.is_valid(probe))
                self.assertFalse(mod_97_10.is_valid(probe))
                self.assertEqual(mod_11_2.is_valid(probe), probe == PROBES[3])
                self.assertFalse(mod_37_36.is_valid(probe))
                self.assertFalse(mod_11_10.is_valid(probe))
        for probe in PROBES:
            with self.subTest(li_peid=probe): self.assertEqual(li_peid.is_valid(probe), probe in (PROBES[1], PROBES[3]))
        for probe in PROBES:
            with self.subTest(ssn=probe): self.assertEqual(ssn.is_valid(probe), probe == PROBES[1])
        for probe in PROBES:
            with self.subTest(nif=probe): self.assertFalse(nif.is_valid(probe))
        self.assertTrue(nif.is_valid('501964843'))
        self.assertFalse(cc.is_valid('501964843'))
        for module in ABSENT_MODULES:
            with self.subTest(absent_module=module):
                with self.assertRaises(ModuleNotFoundError): importlib.import_module(module)
        self.assertTrue(cc.is_valid(PROBES[2]))
        self.assertFalse(cc.is_valid('501964843'))
        from stdnum.cr import cpf as cr_cpf
        from stdnum.eg import tn as eg_tn
        from stdnum.at import vnr as at_vnr
        from stdnum.ca import bn as ca_bn
        from stdnum import cusip
        from stdnum.fr import siren as fr_siren
        from stdnum.gn import nifp as gn_nifp
        from stdnum.bg import vat as bg_vat
        from stdnum.gr import vat as gr_vat
        from stdnum.pe import cui as pe_cui
        from stdnum.au import tfn as au_tfn
        from stdnum.gb import vat as gb_vat
        from stdnum.ca import sin as ca_sin
        from stdnum.nl import bsn as nl_bsn
        from stdnum.az import voen as az_voen
        from stdnum.cl import rut as cl_rut
        from stdnum.mz import nuit as mz_nuit
        from stdnum.no import orgnr as no_orgnr
        from stdnum.au import acn as au_acn
        from stdnum.ch import uid as ch_uid
        from stdnum.ee import kmkr as ee_kmkr
        from stdnum import isbn
        from stdnum.it import aic as it_aic
        from stdnum.pl import regon as pl_regon
        from stdnum.py import ruc as py_ruc
        from stdnum.sn import ninea as sn_ninea
        from stdnum.us import rtn as us_rtn
        from stdnum.us import itin as us_itin
        from stdnum.ch import esr as ch_esr
        from stdnum.dz import nif as dz_nif
        for module, accepted in ((cr_cpf, (1, 2, 3)), (eg_tn, (1, 2, 3)), (at_vnr, ()), (ca_bn, (1, 2)), (cusip, (1, 2)), (fr_siren, (1, 2)), (gn_nifp, (1, 2)), (bg_vat, (2,)), (gr_vat, (2,)), (pe_cui, ()), (au_tfn, (1, 2)), (gb_vat, (1, 2)), (ca_sin, (1,)), (nl_bsn, (1,)), (az_voen, (1,)), (cl_rut, (2, 3)), (mz_nuit, (2, 3)), (no_orgnr, (2, 3)), (au_acn, (2,)), (ch_uid, (2,)), (co_nit, (2,)), (ee_kmkr, (2,)), (isbn, (2,)), (it_aic, (2,)), (pl_regon, (2,)), (py_ruc, (2,)), (sn_ninea, (2,)), (us_rtn, (2,)), (us_itin, (3,)), (ch_esr, ()), (dz_nif, ())):
            with self.subTest(false_friend=module.__name__):
                self.assertEqual(tuple(i for i, p in enumerate(PROBES) if module.is_valid(p)), accepted)
        for module in (md_idno, pk_cnic, kr_rrn, jp_cn, mk_edb, fr_nif):
            with self.subTest(rejects_all=module.__name__):
                for probe in PROBES: self.assertFalse(module.is_valid(probe))
        for mod in (ar_dni, casrn):
            with self.subTest(rejects_all=mod.__name__):
                for probe in PROBES: self.assertFalse(mod.is_valid(probe))
        for probe in PROBES:
            with self.subTest(kontonr=probe): self.assertFalse(no_kontonr.is_valid(probe))
        for probe in PROBES:
            with self.subTest(ean=probe): self.assertFalse(ean.is_valid(probe))
        self.assertFalse(imei.is_valid(PROBES[2]))
        self.assertFalse(meid.is_valid(PROBES[2]))
        self.assertFalse(imei.is_valid(PROBES[0]))
        self.assertFalse(meid.is_valid(PROBES[0]))
        for probe in PROBES:
            with self.subTest(iban=probe):
                self.assertIsInstance(validators.iban(probe), ValidationError)
                with self.assertRaises(InvalidChecksum) as ctx: stdnum_iban.validate(probe)
                self.assertIs(type(ctx.exception), InvalidChecksum)
                self.assertFalse(es_iban.is_valid(probe))
        self.assertEqual(stdnum_iban.validate('PT77000000000000000000000'), 'PT77000000000000000000000')
        with self.assertRaises(TypeError): validators.card('000000000ZZ4')
        for name in VALIDATORS_ABSENT:
            with self.subTest(absent=name): self.assertFalse(hasattr(validators, name))
        for fn in (validators.visa, validators.mastercard, validators.amex, validators.isin, validators.iban, validators.email, validators.url):
            for probe in PROBES:
                with self.subTest(validator=fn.__name__, probe=probe):
                    self.assertIsInstance(fn(probe), ValidationError)
        for i, probe in enumerate(PROBES):
            with self.subTest(identifier_schemes=probe):
                expected = [[], ['gnd', 'pmid'], ['ror', 'pmid'], ['pmid'], [], [], [], []][i]
                self.assertEqual(idutils.detect_identifier_schemes(probe), expected)
                for fn in (idutils.is_ean13, idutils.is_isbn13, idutils.is_orcid): self.assertFalse(fn(probe))
                for fn in (idutils.is_ean8, idutils.is_issn): self.assertFalse(fn(probe))
                self.assertIsNone(idutils.is_doi(probe))
        self.assertEqual(idutils.normalize_pid('000000000ZZ4', 'cc'), '000000000ZZ4')
        self.assertEqual(idutils.to_url('000000000ZZ4', 'cc'), '')
        self.assertFalse('cc' in idutils.IDUTILS_PID_SCHEMES)
        self.assertFalse('pt' in idutils.IDUTILS_PID_SCHEMES)
        for i, probe in enumerate(PROBES):
            with self.subTest(idutils=probe):
                self.assertEqual(idutils.is_pmid(probe) is not None, i in (1, 2, 3))
                self.assertEqual(idutils.is_gnd(probe) is not None, i == 1)
                self.assertEqual(bool(idutils.is_viaf(probe)), i in (1, 3))
                self.assertFalse(bool(idutils.is_isbn10(probe)))
                self.assertFalse(bool(idutils.is_isbn(probe)))
                self.assertFalse(idutils.is_issn(probe))
                self.assertFalse(idutils.is_ean13(probe))
                self.assertFalse(idutils.is_ean8(probe))
                self.assertFalse(idutils.is_ean(probe))
        for probe in ('000000000ZZ4', '123456782', '000000000'):
            with self.subTest(isin=probe): self.assertFalse(std_isin.is_valid(probe))
        fresh = subprocess.run([sys.executable, '-c', 'import stdnum; print(hasattr(stdnum, "pt"))'], capture_output=True, text=True)
        self.assertEqual(fresh.stdout.strip(), 'False')
        fresh = subprocess.run([sys.executable, '-c', 'import stdnum.pt; print(hasattr(stdnum.pt, "nif"), hasattr(stdnum.pt, "vat"), hasattr(stdnum.pt, "cc"))'], capture_output=True, text=True)
        self.assertEqual(fresh.stdout.strip(), 'True True False')
        fresh = subprocess.run([sys.executable, '-c', 'import stdnum.pt.cc; import stdnum.pt as m; print(hasattr(m, "cc"), hasattr(m, "nif"), hasattr(m, "vat"))'], capture_output=True, text=True)
        self.assertEqual(fresh.stdout.strip(), 'True True True')
        fresh = subprocess.run([sys.executable, '-c', 'import stdnum.pt.nif; import stdnum.pt as m; print(hasattr(m, "nif"), hasattr(m, "vat"), hasattr(m, "cc"))'], capture_output=True, text=True)
        self.assertEqual(fresh.stdout.strip(), 'True True False')
        for module in ('stdnum.pt.vat', 'stdnum.pt.iban', 'stdnum.pt.tin', 'stdnum.pt.nipc', 'stdnum.pt.bi'):
            fresh = subprocess.run([sys.executable, '-c', 'import ' + module], capture_output=True, text=True)
            self.assertNotEqual(fresh.returncode, 0)
            self.assertIn('ModuleNotFoundError', fresh.stderr)

    def test_6_cli(self):
        def run(*args): return subprocess.run([sys.executable, '-m', 'pt_cc_validation_claim_audit', *args], cwd=str(ROOT), capture_output=True, text=True)
        self.assertEqual(run('--version').stdout.strip(), '0.1.0')
        for wording, expected in [('documented pt cc validation claim false', (True, False)), ('pt cc validation claim audit', (True, False)), ('documented no pt cc validation claim false', (False, True))]:
            script = 'import json; from pt_cc_validation_claim_audit.audit import claims; print(json.dumps(claims(' + repr(wording) + ')))'
            result = subprocess.run([sys.executable, '-c', script], cwd=str(ROOT), capture_output=True, text=True)
            with self.subTest(cli_claim=wording):
                self.assertEqual(result.returncode, 0)
                self.assertEqual(tuple(json.loads(result.stdout)), expected)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root / 'README.md').write_text('validate cc')
            result = run('audit', tmp, '--json'); self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)['findings'][0]['id'], 'documented-pt-cc-validation-claim-false')
            (root / 'main.py').write_text('from stdnum.pt.cc import validate\nvalidate(x)')
            self.assertEqual(run('audit', tmp).returncode, 0)
            (root / 'README.md').write_text('no cc validation')
            result = run('audit', tmp, '--json'); self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)['findings'][0]['id'], 'documented-no-pt-cc-validation-claim-false')
            self.assertEqual(run('audit', tmp, '--fail-on', 'documented-no-pt-cc-validation-claim-false').returncode, 1)
            self.assertEqual(run('audit', tmp, '--fail-on', 'documented-pt-cc-validation-claim-false').returncode, 2)
            self.assertEqual(run('audit', tmp, '--ignore', 'documented-no-pt-cc-validation-claim-false').returncode, 0)
            self.assertEqual(run('audit', tmp, '--ignore', 'documented-no-pt-cc-validation-claim-false,documented-pt-cc-validation-claim-false').returncode, 0)
            (root / 'main.py').unlink(); (root / 'README.md').write_text('validate cc')
            (root / 'tests').mkdir(); (root / 'tests' / 'test_x.py').write_text('from stdnum.pt.cc import validate\nvalidate(x)')
            result = run('audit', tmp, '--json'); self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)['findings'][0]['severity'], 'MEDIUM')
            (root / 'README.md').write_text('nothing to see here')
            self.assertEqual(run('audit', tmp).returncode, 0)
            (root / 'README.md').write_text('validate cc')
            self.assertIn('Claim:', run('audit', tmp, '--verbose').stderr)
            doc = '\n\n'.join(list(PTCCVALIDATION) + list(NOPTCCVALIDATION) + list(GENERIC_NAMES) + list(HAZARD_SENTENCES))
            (root / 'README.md').write_text(doc)
            result = run('audit', tmp, '--json'); self.assertEqual(result.returncode, 2)
            self.assertEqual([item['id'] for item in json.loads(result.stdout)['findings']], ['documented-pt-cc-validation-claim-false'])
            (root / 'main.py').write_text('from stdnum.pt.cc import validate\nvalidate(x)')
            result = run('audit', tmp, '--json'); self.assertEqual(result.returncode, 2)
            self.assertEqual([item['id'] for item in json.loads(result.stdout)['findings']], ['documented-no-pt-cc-validation-claim-false'])
        self.assertEqual(run('audit', '/nonexistent/r372').returncode, 1)
        self.assertEqual(run('audit', str(ROOT)).returncode, 0)
        self.assertEqual(audit(ROOT)['findings'], [])
        readme = (ROOT / 'README.md').read_text()
        self.assertEqual(claims(prose(readme)), (False, False))
        self.assertNotIn('the phrase', readme.lower()); self.assertNotIn('a tool that', readme.lower())
        self.assertEqual(readme.splitlines()[1], '# pt cc validation claim audit')
        self.assertIn('pt cc validation claim audit', readme)
        self.assertEqual(len(REQUIRED_SENTENCES), 54)
        self.assertEqual(len(NEIGHBOURS), 204)
        self.assertEqual(len(HAZARD_SENTENCES), 83)
        for sentence in REQUIRED_SENTENCES:
            with self.subTest(required=sentence[:40]): self.assertIn(sentence, readme)
        for line in NEIGHBOURS:
            with self.subTest(neighbour=line[:40]): self.assertIn(line, readme)
        flat = ' '.join(readme.split())
        for sentence in HAZARD_SENTENCES:
            with self.subTest(hazard=sentence[:40]): self.assertIn(' '.join(sentence.split()), flat)

if __name__ == '__main__': unittest.main()
