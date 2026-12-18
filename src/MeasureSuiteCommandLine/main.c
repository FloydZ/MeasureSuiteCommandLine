#define _DEFAULT_SOURCE // mkstemps
#include <signal.h>//  sigaction
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h> // close, unlink

#include <measuresuite.h>

/// helper struct for the python interface
typedef struct ARG_t {
	int arg_width;
	int arg_num_in;
	int arg_num_out;
	int chunksize;
	int num_batches;
	int batch_size;
} ARG;

/// helper function to print the last error
/// \param ms[in]: measuresuite_t struct
/// \param tpl_str[in]: format string of the error
void error_handling_helper_template_str(const measuresuite_t ms,
                                        const char *tpl_str) {
	const int len = 1000;
	char *s = (char *)calloc(1, len * sizeof(char));
	ms_sprintf_error(ms, s, len);
	fprintf(stderr, tpl_str, s);
	free(s);
}

/// helper function for debugging and error managment
/// \param ms[in]: measuresuite_t struct
void error_handling_helper(measuresuite_t ms) {
	error_handling_helper_template_str(ms, "Failed. Reason: %s\n");
}

/// NOTE: needs AssemblyLine, which is compiled using the "-DUSE_ASSEMBLYLINE"
    ///     make/cmake flag
/// \param asm_code[in]: the assembler code as a string not bench. 
/// \param arg
/// \return 1 on error, else 0
int bench_asm(const char *asm_code,
              const ARG *arg) {
	measuresuite_t ms = NULL;

	if (ms_initialize(&ms,
						arg->arg_width,
						arg->arg_num_in,
						arg->arg_num_out)) {
		error_handling_helper_template_str(ms,
            "Failed to ms_initialize. Reason: %s.");
		return 1;
	}

    int id = -1;
	if (ms_load_data(ms, ASM, (uint8_t *)asm_code, strlen(asm_code),
                     NULL, &id)) {
		error_handling_helper_template_str(ms,
            "Failed to measure_init. Reason: %s.");
		return 2;
	}

	// measure
	if (ms_measure(ms, 
				   arg->batch_size,
	               arg->num_batches)) {
		error_handling_helper_template_str(ms,
            "Failed to measure. Reason: %s.");
		return 3;
	}


	const char *output = NULL;
	size_t jsonlen = 0;
	ms_get_json(ms, &output, &jsonlen);

    // well just print the python stuff 
	printf("%s\n", output);

	if (ms_terminate(ms)) {
		error_handling_helper_template_str(ms,
            "Failed to measure_end. Reason: %s.");
		return 4;
	}

	return 0;
}

/// \param path[in]: path to a object *.o file
/// \param symbol[in]: symbol to bench
/// \param arg[in]: arguments
/// \return 1 on error, else 0
int bench_object(const char *path,
                 const char *symbol,
                 const ARG *arg) {
	measuresuite_t ms = NULL;
	if (ms_initialize(&ms,
						arg->arg_width,
						arg->arg_num_in,
						arg->arg_num_out)) {
		error_handling_helper_template_str(ms,
            "Failed to ms_initialize. Reason: %s.");
		printf("error 1\n");
		return 1;
	}

    int id = -1;
	if (ms_load_file(ms, ELF, path, symbol, &id)) {
		error_handling_helper_template_str(ms,
            "Failed to measure_init. Reason: %s.");
		return 2;
	}

	// measure
	if (ms_measure(ms, 
				   arg->batch_size,
	               arg->num_batches)) {
		error_handling_helper_template_str(ms,
            "Failed to measure. Reason: %s.");
		return 3;
	}

	const char *output = NULL;
	size_t jsonlen = 0;
	ms_get_json(ms, &output, &jsonlen);

    // well just print the python stuff 
	printf("%s\n", output);

	if (ms_terminate(ms)) {
		error_handling_helper_template_str(ms,
            "Failed to measure_end. Reason: %s.");
		return 4;
	}

	return 0;
}

/// \param library_path[in]: path to the .so file 
/// \param arg
/// \return 1 on error, else 0
int bench_shared_object(const char *library_path,
                        const char *symbol,
                        const ARG *arg) {
	measuresuite_t ms = NULL;
	if (ms_initialize(&ms,
						arg->arg_width,
						arg->arg_num_in,
						arg->arg_num_out)) {
		error_handling_helper_template_str(ms,
            "Failed to ms_initialize. Reason: %s.");
		return 1;
	}

    int id = -1;
	if (ms_load_file(ms, SHARED_OBJECT, library_path, symbol, &id)) {
		error_handling_helper_template_str(ms,
            "Failed to measure_init. Reason: %s.");
		return 2;
	}

	// measure
	if (ms_measure(ms, 
				   arg->batch_size,
	               arg->num_batches)) {
		error_handling_helper_template_str(ms,
            "Failed to measure. Reason: %s.");
		return 3;
	}

	const char *output = NULL;
	size_t jsonlen = 0;
	ms_get_json(ms, &output, &jsonlen);

    // well just print the python stuff 
	printf("%s\n", output);

	if (ms_terminate(ms)) {
		error_handling_helper_template_str(ms,
            "Failed to measure_end. Reason: %s.");
		return 4;
	}

	return 0;
}

/// This function compiles the given c code to a shared library in a fresh
/// temporary file.
/// \param lib_path[out]: path of the .so file, at least 32 bytes. The caller
/// 	must unlink it.
/// \param c_code[in]: input c code.
/// \return 0 on success
int compile_c_code(char *lib_path,
                   const char *c_code) {
	char c_file[] = "/tmp/measuresuite_XXXXXX.c";
	int fd = mkstemps(c_file, 2);
	if (fd == -1) {
		perror("compile_c_code");
		return 1;
	}
	FILE *f = fdopen(fd, "w");
	if (f == NULL || fputs(c_code, f) == EOF || fclose(f) != 0) {
		perror("compile_c_code");
		unlink(c_file);
		return 1;
	}

	strcpy(lib_path, "/tmp/measuresuite_XXXXXX.so");
	fd = mkstemps(lib_path, 3);
	if (fd == -1) {
		perror("compile_c_code");
		unlink(c_file);
		return 1;
	}
	close(fd);

	char command[128];
	snprintf(command, sizeof(command),
	         "cc -O3 -march=native -shared -fPIC -o %s %s", lib_path, c_file);
	const int ret = system(command);
	unlink(c_file);
	if (ret != 0) {
		unlink(lib_path);
	}
	return ret;
}

/// compiles `c_code`, and measures it against `asm_code`. Prints the json.
/// \param c_code[in]: c code, which will be compiled to a library
/// \param asm_code[in]: assembly (intel syntax) corresponding to the c code
/// \param symbol[in]: name of the function in `c_code`
/// \return 0 on success
int bench(const char *c_code,
		  const char *asm_code,
		  const char *symbol,
          const int arg_width,
		  const int arg_num_in,
		  const int arg_num_out) {
	const int num_batches = 31, batch_size = 150; // `ms` defaults

	char lib_path[32];
	if (compile_c_code(lib_path, c_code) != 0) {
		fprintf(stderr, "ERROR: bench: could not compile the c_code\n");
		return 1;
	}

	int ret = 0, id_c = -1, id_asm = -1; // -1: load into a new function
	measuresuite_t ms = NULL;
	if (ms_initialize(&ms, arg_width, arg_num_in, arg_num_out)) {
		fprintf(stderr, "ERROR: bench: could not initialize measuresuite\n");
		unlink(lib_path);
		return 2;
	}

	if (ms_load_file(ms, SHARED_OBJECT, lib_path, symbol, &id_c) ||
	    ms_load_data(ms, ASM, (const uint8_t *)asm_code, strlen(asm_code),
	                 NULL, &id_asm) ||
	    ms_measure(ms, batch_size, num_batches)) {
		error_handling_helper(ms);
		ret = 3;
	} else {
		const char *json = NULL;
		size_t json_len = 0;
		ms_get_json(ms, &json, &json_len);
		printf("%s\n", json);
	}

	if (ms_terminate(ms)) {
		ret = 4;
	}
	unlink(lib_path);
	return ret;
}


#ifdef USE_MAIN
/// EXAMPLE
/// test code for the shell
/// #include <stdint.h>
/// void add_two_numbers(uint64_t *o, const uint64_t *i0, const uint64_t *i1) {
/// 	*o = *i0 + *i1;
/// }
/// mov rax, [rsi]
/// add rax, [rdx]
/// mov [rdi], rax
/// ret
/// bash command
/// ./main "#include <stdint.h>
/// void add_two_numbers(uint64_t *o, const uint64_t *i0, const uint64_t *i1) {
///         *o = *i0 + *i1;
/// }" "mov rax, [rsi]
/// add rax, [rdx]
/// mov [rdi], rax
/// ret
/// " add_two_numbers 1 2 1
///
int main(int argc, char *argv[]) {
	if (argc != 7) {
		printf("arguments: `c_code` `asm_code` `target` `arg_width` `arg_num_in` `arg_num_out`\n");
		return 1;
	}

	const char *c_code = argv[1];
	const char *asm_code = argv[2];
	const char *target = argv[3];
	const int arg_width = atoi(argv[4]);
	const int arg_num_in = atoi(argv[5]);
	const int arg_num_out = atoi(argv[6]);

	return bench(c_code, asm_code, target, arg_width, arg_num_in, arg_num_out);
}
#endif
