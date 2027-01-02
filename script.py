import os
import shutil


def main():
    flag_cmake_enabled = False

    if not os.path.exists(os.path.basename(os.getcwd()) + ".ioc"):
        print("[ERROR] not in a stm32cube project")
        print("stm32cubeのプロジェクト内ではありません")
        exit(1)

    # .gitignoreの配置
    if not os.path.exists(".gitignore"):
        print('[INFO] placing ".gitignore" ...')
        print('".gitignore"を配置しています．．．')
        shutil.copy(os.path.dirname(__file__) + "/templates/.gitignore", ".gitignore")

    # .git確認
    if not os.path.exists(".git"):
        print('[WARNING] We strongly recommend using "git" before running this script')
        print("まずgit initしてください")
        print()
        print("next step:")
        print('run "git init" and run this script')
        print('"git init"してからもう一度実行してください')
        exit(1)

    # app.cとapp.hの配置
    if not os.path.exists("Core/Src/app.cpp"):
        print('[QUESTION] Is it OK to place "app.h" and "app.cpp" and modify "main.*"?')
        print('"app.h"と"app.h"を配置してmainを編集してもよろしいでしょうか？')
        while True:
            decision = input("[y/n]: ").lower()
            if decision in ["y", "n"]:
                break
        if decision == "y":
            print('[INFO] placing "app.h" ...')
            print('"app.h"を配置しています．．．')
            shutil.copy(
                os.path.dirname(__file__) + "/templates/app.h", "Core/Inc/app.h"
            )
            print('[INFO] placing "app.cpp" ...')
            print('"app.cpp"を配置しています．．．')
            shutil.copy(
                os.path.dirname(__file__) + "/templates/app.cpp", "Core/Src/app.cpp"
            )
            print('[INFO] modifying "main.h" ...')
            print('"main.h"を編集しています．．．')
            with open("Core/Inc/main.h") as f:
                rawFile = f.readlines()
            if any("USER CODE BEGIN Includes" in l for l in rawFile):
                with open("Core/Inc/main.h", "w") as f:
                    for l in rawFile:
                        f.write(l)
                        if "USER CODE BEGIN Includes" in l:
                            f.write("#include <app.h>\n")
            else:
                print('[ERROR] cannnot find "USER CODE BEGIN Includes"')
                print("インクルードすべき場所を見つけられませんでした")
            print('[INFO] modifying "main.c" ...')
            print('"main.c"を編集しています．．．')
            with open("Core/Src/main.c") as f:
                rawFile = f.readlines()
            if any("USER CODE BEGIN 2" in l for l in rawFile):
                flag = False
                for i in range(len(rawFile)):
                    if "USER CODE BEGIN WHILE" in rawFile[i]:
                        if i + 2 < len(rawFile):
                            if "while" in rawFile[i + 1] and "{" in rawFile[i + 2]:
                                flag = True
                                rawFile.insert(i + 3, "    user_loop();\n")
                if flag:
                    with open("Core/Src/main.c", "w") as f:
                        for l in rawFile:
                            f.write(l)
                            if "USER CODE BEGIN 2" in l:
                                f.write("  user_setup();\n")
                else:
                    print(
                        '[ERROR] cannnot find "USER CODE BEGIN WHILE". We cannot write "user_loop()".'
                    )
                    print(
                        "user_loop()を書くべき場所，whileループを見つけられませんでした"
                    )
            else:
                print(
                    '[ERROR] cannnot find "USER CODE BEGIN 2". We cannot write "user_setup()".'
                )
                print("user_setup()を書くべき場所を見つけられませんでした")

    # CMakeLists.txtの編集
    if not os.path.exists("CMakeLists.txt"):
        print('[INFO] there are no "CMakeLists.txt"')
        print('"CMakeLists.txt"が見つからないため，設定を行いません．')
    else:
        flag_cmake_enabled = True
        with open("CMakeLists.txt") as f:
            rawFile = f.readlines()
        if not any("enable_language" in l and "CXX" in l for l in rawFile):
            print('[INFO] modifying "CMakeLists.txt" ...')
            print('"CMakeLists.txt"を編集しています．．．')
            if any("CMAKE_C_EXTENSIONS" in l for l in rawFile):
                if any("enable_language" in l for l in rawFile) and any(
                    "Enable CMake support for" in l for l in rawFile
                ):
                    with open("CMakeLists.txt", "w") as f:
                        for l in rawFile:
                            if "CMAKE_C_EXTENSIONS" in l:
                                l += "\n"
                                l += "set(CMAKE_CXX_STANDARD 14)\n"
                                l += "set(CMAKE_CXX_STANDARD_REQUIRED ON)\n"
                                l += "set(CMAKE_CXX_EXTENSIONS ON)\n"
                            if "Enable CMake support for" in l:
                                l = l.replace("ASM and C", "ASM and C and CXX")
                            if "enable_language" in l:
                                l = l.replace("C ASM", "C CXX ASM")
                            f.write(l)
                        # fmt: off
                        f.write("\n")
                        f.write("if(WIN32)\n")
                        f.write("    add_custom_command(TARGET ${CMAKE_PROJECT_NAME} POST_BUILD\n")
                        f.write("        COMMAND ${CMAKE_COMMAND} -E copy_if_different\n")
                        f.write("            ${CMAKE_BINARY_DIR}/compile_commands.json\n")
                        f.write("            ${CMAKE_SOURCE_DIR}/compile_commands.json\n")
                        f.write("    )\n")
                        f.write("else()\n")
                        f.write("    file(CREATE_LINK\n")
                        f.write("        ${CMAKE_BINARY_DIR}/compile_commands.json\n")
                        f.write("        ${CMAKE_SOURCE_DIR}/compile_commands.json\n")
                        f.write("    SYMBOLIC)\n")
                        f.write("endif()\n")
                        # fmt: on
                    if os.path.exists("Core/Src/app.cpp"):
                        if any("Add user sources here" in l for l in rawFile):
                            with open("CMakeLists.txt") as f:
                                rawFile = f.readlines()
                            with open("CMakeLists.txt", "w") as f:
                                for l in rawFile:
                                    if "Add user sources here" in l:
                                        l += (
                                            "    ${CMAKE_SOURCE_DIR}/Core/Src/app.cpp\n"
                                        )
                                    f.write(l)
                        else:
                            print('[ERROR] cannnot find "Add user sources here"')
                            print(
                                "ユーザのソースファイルを追加すべき場所を見つけられません"
                            )
                else:
                    print(
                        '[ERROR] cannnot find "enable_language". We cannot add the "CXX".'
                    )
                    print("言語設定が見つかりません．CXXを追加できません")
            else:
                print(
                    '[ERROR] cannnot find "CMAKE_C_EXTENSIONS". We cannot set the CXX compiler.'
                )
                print(
                    "Cコンパイラの設定が見つかりません．CXXコンパイラの設定を行いません"
                )

    # clang-format
    if not os.path.exists(".clang-format"):
        print('[INFO] placing ".clang-format" ...')
        print('".clang-format"を配置しています．．．')
        shutil.copy(
            os.path.dirname(__file__) + "/templates/.clang-format", ".clang-format"
        )

    # PlatformIO
    if not os.path.exists("platformio.ini"):
        print('[QUESTION] Is it OK to place "platformio.ini"?')
        print('"platformio.ini"を配置してもよろしいでしょうか？')
        while True:
            decision = input("[y/n]: ").lower()
            if decision in ["y", "n"]:
                break
        if decision == "y":
            print(
                '[QUESTION] Please specify the board name(You can open the Board Explorer with "pio boards" or create PlatformIO projects in VSCode and check the board)'
            )
            print(
                'ボードを指定してください("pio boards"コマンドでボードのリストを閲覧できます．もしくは，VSCodeでプロジェクトを実際に作成して確認してください．)'
            )
            board_name = input("[the board name]: ")
            print('[INFO] placing "platformio.ini" ...')
            print('"platformio.ini"を配置しています．．．')
            shutil.copy(
                os.path.dirname(__file__) + "/templates/platformio.ini",
                "platformio.ini",
            )
            with open("platformio.ini") as f:
                rawFile = f.readlines()
            with open("platformio.ini", "w") as f:
                for l in rawFile:
                    if "env:" in l:
                        l = l.replace("env:", "env:" + board_name)
                    if "board = " in l:
                        l = l.replace("board = ", "board = " + board_name)
                    f.write(l)

    # STM32CubeIDE config
    if os.path.exists(".cproject"):
        if os.path.exists("Core/Startup"):
            print('[INFO] deleting "Core/Startup" ...')
            print('"Core/Startup"を削除しています．．．')
            shutil.rmtree("Core/Startup")

    if not flag_cmake_enabled:
        print()
        print("next step(recommended):")
        print(
            '"Open CubeMX and set "Project Manager/Project/"Toolchain/IDE"" to "CMake" and GENERATE CODE'
        )
        print(
            'CubeMXを開き，"Project Manager/Project/"Toolchain/IDE""を"CMake"と設定し，GENERATE CODEしてください'
        )
        print("and run this script")
        print("その後，もう一度実行してください")
        exit()

    with open(os.path.basename(os.getcwd()) + ".ioc") as f:
        rawFile = f.readlines()
    if not any("TargetToolchain" in l and "STM32CubeIDE" in l for l in rawFile):
        print()
        print("next step(recommended):")
        print(
            '"Open CubeMX and set "Project Manager/Project/"Toolchain/IDE"" to "STM32CubeIDE" and GENERATE CODE'
        )
        print(
            'CubeMXを開き，"Project Manager/Project/"Toolchain/IDE""を"STM32CubeIDE"と設定し，GENERATE CODEしてください'
        )
        print("and run this script")
        print("その後，もう一度実行してください")
        exit()

    with open(".project") as f:
        if not any("ccnature" in l for l in f):
            print()
            print("next step(recommended):")
            print('Open CubeIDE and right click project, then click "Convert to C++"')
            print(
                'CubeIDEを開き，プロジェクトを右クリックし，"Convert to C++"をクリックしてください'
            )
            exit()

    if not any("CoupleFile" in l and "true" in l for l in rawFile):
        print()
        print("next step(recommended):")
        print(
            '"Open CubeMX and check the checkbox "Project Manager/Code Generator/Generated files/[]Generate peripheral initialization as a pair of ..." and GENERATE CODE'
        )
        print(
            'CubeMXを開き，"Project Manager/Code Generator/Generated files/[]Generate peripheral initialization as a pair of ..."にチェックを入れ，GENERATE CODEしてください'
        )
        exit()


if __name__ == "__main__":
    main()
